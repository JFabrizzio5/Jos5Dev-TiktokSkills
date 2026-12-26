"""Micrófono en otra computadora de la misma red. Ella abre https://IP:4722/<clave> (micro.html), manda audio float32 sin comprimir
y el teleprompter de la Mac lo recibe en /remoto/audio como si fuera local. Cada paquete va numerado: si falla la red, se reintenta y no se pierde ni se duplica."""
import http.cookies, json, queue, re, secrets, ssl, subprocess, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import camara
AQ = Path(__file__).resolve().parent; T = AQ / 'tomas'; P = 4722; SR = 48000
def ip():
    for i in range(8):
        x = subprocess.run(['ipconfig', 'getifaddr', f'en{i}'], capture_output=True, text=True).stdout.strip()
        if x: return x
    return ''
IP = ip()
def clave():
    k = AQ / '.clave-micro'
    if not k.exists(): k.touch(0o600); k.write_text(''.join(secrets.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(8)))
    return k.read_text().strip()
CL = clave(); URL = f'https://{IP}:{P}/{CL}'
def cert():
    c, k = AQ / f'.cert-{IP}.pem', AQ / f'.cert-{IP}.key'
    if not (c.exists() and k.exists()):
        k.touch(0o600); subprocess.run(['/usr/bin/openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '365', '-keyout', str(k), '-out', str(c), '-subj', '/CN=Grabadora', '-addext', f'subjectAltName=IP:{IP}'], check=True, capture_output=True); k.chmod(0o600)
    return c, k
class Estado:
    def __init__(s): s.l = threading.Lock(); s.oyen = []; s.ses = ''; s.n = -1; s.nombre = ''; s.visto = 0.; s.graba = False; s.viejas = set(); s.toma = ''; s.camara = ''; s.video = {}; s.vn = {}
    def info(s): return {'url': URL if IP else '', 'conectada': time.time() - s.visto < 3, 'nombre': s.nombre, 'camara': s.camara, 'video': s.video, 'graba': s.graba}
    def pon(s, g):
        with s.l:
            if g and not s.graba: s.toma = time.strftime('%m%d%H%M%S')
            s.graba = g
    def pedazo(s, toma, n, fin, b):
        """Video de la webcam, en pedazos numerados que se pegan en orden."""
        f = T / f'cam-{toma}.webm'
        with s.l:
            v = s.vn.get(toma, 0)
            if n < v: return 200, {}
            if n > v or (f.stat().st_size if v else 0) > 3_000_000_000: return 409, {'error': 'El video llegó incompleto'}
            with open(f, 'ab' if v else 'wb') as h: h.write(b)
            s.vn[toma] = n + 1
        s.video = {'archivo': f.name, 'estado': 'midiendo' if fin else 'llegando'}
        if fin: threading.Thread(target=s.revisa, args=(f,), daemon=True).start()
        return 200, {}
    def revisa(s, f):
        try: s.video = {'archivo': f.name, 'estado': 'listo', **camara.mide(f)}
        except Exception as e: s.video = {'archivo': f.name, 'estado': 'listo', 'avisos': [('mal', 'No pude leer el video de la webcam.')]}; print('camara', repr(e), flush=True)
        f.with_suffix('.cam').write_text(json.dumps(s.video, ensure_ascii=False, indent=1))
    def entra(s, ses, n, nombre, b):
        with s.l:
            if ses in s.viejas: return 409, {'error': 'Se abrió el micrófono en otra ventana. Cierra esta.'}
            if ses != s.ses:
                if s.ses: s.viejas.add(s.ses)
                s.ses = ses; s.n = n - 1
            s.visto = time.time(); s.nombre = nombre
            if n > s.n + 1: return 409, {'error': 'Faltó un pedazo de audio. Recarga esta página.'}
            if n == s.n + 1:
                s.n = n
                if b: [q.put(b) for q in s.oyen]
            return 200, {'graba': s.graba, 'oyen': len(s.oyen), 'toma': s.toma}
    def oye(s, h):
        """Deja abierta la respuesta y va soltando paquetes: 4 bytes de tamaño + float32."""
        q = queue.Queue()
        with s.l: s.oyen.append(q)
        try:
            h.send_response(200); h.send_header('Content-Type', 'application/octet-stream'); h.send_header('Cache-Control', 'no-store'); h.end_headers()
            while True:
                try: b = q.get(timeout=1)
                except queue.Empty: b = b''                       # latido: así se nota si la página ya se cerró
                h.wfile.write(len(b).to_bytes(4, 'little') + b); h.wfile.flush()
        except OSError: pass
        finally:
            with s.l: s.oyen.remove(q); s.graba = s.graba and bool(s.oyen)
E = Estado()
class M(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'; timeout = 60
    def log_message(self, *a): pass
    def manda(self, c, b, t='application/json; charset=utf-8', x={}):
        b = b if isinstance(b, bytes) else json.dumps(b, ensure_ascii=False).encode(); self.send_response(c); self.send_header('Content-Type', t); self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store'); [self.send_header(*i) for i in x.items()]; self.end_headers(); self.wfile.write(b)
    def suyo(self, clave=None):
        o = f'https://{IP}:{P}'; c = http.cookies.SimpleCookie(self.headers.get('Cookie', '')).get('micro')
        return self.headers.get('Host') == f'{IP}:{P}' and self.headers.get('Origin', o) == o and secrets.compare_digest((clave if clave is not None else c.value if c else '').encode(), CL.encode())
    def do_GET(self):
        if self.suyo(self.path.strip('/')): return self.manda(200, (AQ / 'micro.html').read_bytes(), 'text/html; charset=utf-8', {'Set-Cookie': f'micro={CL}; Path=/; Max-Age=604800; Secure; HttpOnly; SameSite=Strict', 'Referrer-Policy': 'no-referrer'})
        self.manda(403, {'error': 'Falta la clave del enlace'})
    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0) or 0); h = self.headers; s = h.get('X-Sesion', '')
        if not self.suyo() or self.path not in ('/audio', '/video') or (self.path == '/audio' and n % 4) or not re.fullmatch(r'\d{0,14}', h.get('X-Toma', '')) or not 0 <= n <= 4_000_000 or not re.fullmatch(r'[a-z0-9]{8,40}', s) or not h.get('X-N', '').isdigit(): self.close_connection = True; return self.manda(403, {'error': 'petición no válida'})
        b = self.rfile.read(n)
        if len(b) != n: self.close_connection = True; return
        if self.path == '/video':
            if not h.get('X-Toma') or h['X-Toma'] != E.toma and h['X-Toma'] not in E.vn: return self.manda(409, {'error': 'Esa toma no existe'})
            return self.manda(*E.pedazo(h['X-Toma'], int(h['X-N']), h.get('X-Fin') == '1', b))
        E.camara = re.sub(r'[^\w .()-]', '', h.get('X-Camara', ''))[:90]; self.manda(*E.entra(s, int(h['X-N']), re.sub(r'[^\w .()-]', '', h.get('X-Nombre', ''))[:80], b))
class S(ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, *a): pass                              # el navegador corta conexiones al rechazar el certificado
def arranca():
    if not IP: return print('Sin red: el micrófono remoto queda apagado', flush=True)
    c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(*cert()); s = S((IP, P), M); s.socket = c.wrap_socket(s.socket, server_side=True, do_handshake_on_connect=False)
    threading.Thread(target=s.serve_forever, daemon=True).start(); print('Micrófono remoto:', URL, flush=True)
