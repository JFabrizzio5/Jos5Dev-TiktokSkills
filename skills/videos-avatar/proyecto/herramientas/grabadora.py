"""Grabadora con teleprompter. Solo escucha en esta computadora.
Correr con: python herramientas/grabadora.py → http://localhost:4720"""
import json, re, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import welch
R = Path(__file__).resolve().parent.parent; AQ = R / 'herramientas'; T = R / 'voz/tomas'; T.mkdir(parents=True, exist_ok=True); PUERTO = 4720
db = lambda v: float(20 * np.log10(max(float(v), 1e-7)))
def guiones():
    o = []
    for q in sorted((R / 'guiones').glob('*.json')):
        d = json.loads(q.read_text()); o.append({'id': q.stem, 'nombre': d.get('nombre', q.stem), 'frases': [{'t': f[0].replace('|', ' '), 'c': f[2]} for f in d['frases']]})
    return o
def revisa(x, sr):
    """Los primeros 3 s son silencio; lo demás, voz."""
    y = x[int(.4 * sr):int(2.8 * sr)]; h = sr // 50; m = lambda z: np.sqrt((z[:len(z) // h * h].reshape(-1, h) ** 2).mean(1)); ruido = db(np.median(m(y))); voz = m(x[int(3.2 * sr):]); act = voz[voz > 10 ** ((ruido + 12) / 20)]
    seg = len(act) * .02; nivel = db(np.sqrt((act ** 2).mean())) if len(act) else -140.; pico = db(abs(x).max()); topes = int((abs(x) > .985).sum()); f, p = welch(y - y.mean(), sr, nperseg=min(len(y), 16384))
    banda = lambda a, b: p[(f >= a) & (f < b)].sum() + 1e-20; zumb = max(10 * np.log10(banda(k - 3, k + 3) / (banda(k - 20, k - 8) + banda(k + 8, k + 20))) for k in (60, 120, 180)); sen = nivel - ruido
    c = []                                                      # cola: cuánto tarda en bajar 20 dB tras cada caída brusca de la voz
    L = 20 * np.log10(voz + 1e-7)
    for i in range(5, len(L) - 25):
        if L[i] > nivel - 4 and L[i + 1:i + 4].max() < L[i] - 5:
            q = np.where(L[i:i + 25] < L[i] - 20)[0]
            if len(q): c.append(q[0] * .02)
    cola = float(np.median(c)) if len(c) >= 3 else None; av = []
    if seg < 1.5: av.append(('mal', 'Casi no se oyó voz. Revisa que el micrófono no esté en silencio y habla después del conteo.'))
    else:
        if topes > 3 or pico > -1: av.append(('mal', 'Se satura: baja la perilla de volumen del micrófono o aléjate un poco.'))
        elif nivel < -36: av.append(('mal', 'Suena muy bajo: acércate a 10–15 cm o sube la perilla.'))
        elif nivel < -30: av.append(('ojo', 'Un poco bajo, pero sirve. Acércate unos centímetros.'))
        else: av.append(('bien', 'El volumen está bien.'))
        if sen < 25: av.append(('mal', 'Hay mucho ruido de fondo: apaga ventilador o aire y acércate al micrófono.'))
        elif sen < 35: av.append(('ojo', 'Hay algo de ruido de fondo. Se puede limpiar.'))
        else: av.append(('bien', 'El fondo está limpio.'))
        if zumb > 9 and ruido > -65: av.append(('ojo', 'Se oye un zumbido eléctrico: prueba otro puerto USB o desconecta el cargador.'))
        if cola and cola > .22: av.append(('ojo', 'Parece que el cuarto tiene eco: acércate más o pon ropa o cobijas cerca.'))
    return {'ruido': round(ruido, 1), 'nivel': round(nivel, 1), 'pico': round(pico, 1), 'topes': topes, 'separacion': round(sen, 1), 'zumbido': round(float(zumb), 1), 'cola': cola, 'segundos_voz': round(seg, 1), 'avisos': av}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def manda(self, c, b, t='application/json; charset=utf-8'):
        b = b if isinstance(b, bytes) else json.dumps(b, ensure_ascii=False).encode(); self.send_response(c); self.send_header('Content-Type', t); self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)
    def local(self): return self.headers.get('Host', '') in (f'localhost:{PUERTO}', f'127.0.0.1:{PUERTO}') and self.headers.get('Origin', f'http://localhost:{PUERTO}') in (f'http://localhost:{PUERTO}', f'http://127.0.0.1:{PUERTO}')
    def do_GET(self):
        if not self.local(): return self.manda(403, {'error': 'solo local'})
        r = self.path.split('?')[0]
        if r == '/': return self.manda(200, (AQ / 'grabadora.html').read_bytes(), 'text/html; charset=utf-8')
        if r == '/guiones': return self.manda(200, guiones())
        self.manda(404, {'error': 'no existe'})
    def do_POST(self):
        if not self.local(): return self.manda(403, {'error': 'solo local'})
        n = int(self.headers.get('Content-Length', 0))
        if self.path != '/toma' or not 0 < n < 400_000_000: return self.manda(400, {'error': 'petición no válida'})
        b = self.rfile.read(n); k = int.from_bytes(b[:4], 'little'); d = json.loads(b[4:4 + k]); x = np.frombuffer(b[4 + k:], '<f4'); sr = int(d['sr']); ident = re.sub(r'[^a-z0-9-]', '', d['id'])[:30] or 'toma'; nom = f"{ident}-{time.strftime('%m%d-%H%M%S')}"
        if len(x) < sr: return self.manda(400, {'error': 'La grabación llegó vacía'})
        sf.write(T / f'{nom}.wav', x, sr, subtype='PCM_24'); d['dur'] = round(len(x) / sr, 2); d['archivo'] = f'{nom}.wav'; d['pico'] = round(db(abs(x).max()), 1)
        if ident == 'prueba': d['revision'] = revisa(x, sr)
        (T / f'{nom}.json').write_text(json.dumps(d, ensure_ascii=False, indent=1)); self.manda(200, d)
if __name__ == '__main__': print(f'http://localhost:{PUERTO}', flush=True); ThreadingHTTPServer(('127.0.0.1', PUERTO), H).serve_forever()
