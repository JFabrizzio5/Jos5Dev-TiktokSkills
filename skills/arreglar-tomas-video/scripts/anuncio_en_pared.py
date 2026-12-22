"""Pone un anuncio en una pared que ya sale en la toma, por DETRÁS de columnas, plantas y personas. Sigue la cámara solo y hereda la luz. Corre en la computadora, sin créditos.

  anuncio_en_pared.py <toma.json> <salida.mp4> [--prueba 5,14,36 hoja.jpg] [--seguir]

toma.json
  video     la toma, en color normal (no HDR)
  zona      [x, y, ancho, alto] del pedazo donde vive la pared (todo lo demás no se toca)
  base      segundo donde mediste
  puntos    8 a 12 esquinas fijas cerca de la pared: azotea, columna, barda [[x, y], …], en pixeles del video completo
  lona      las cuatro esquinas del anuncio: sup-izq, sup-der, inf-der, inf-izq. Pueden salirse del cuadro
  anim      espectacular.gray (sale de espectacular_cuadros.mjs, 1150x500 a 30) o, en su lugar, lona_png con una imagen fija
  fase      segundos para escoger con qué lámina arranca · luz y bruma, qué tan encendido se ve
  mascara   true guarda además la silueta en <salida>-lona.mkv, para dejar encendido solo el anuncio
  como      "otra.json": misma pared, otra toma. No hay que medir nada: la encuentra sola

El seguimiento queda en <salida>.npy y se reutiliza; --seguir lo rehace."""
import json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
np.seterr(all='ignore'); A = os.path.dirname(os.path.abspath(__file__))
def _zona():                                                                                       # recorte (x, y, ancho, alto) donde vive la pared; los procesos hijos también lo leen de aquí
    try:
        j = sys.argv[1]; c = json.load(open(j)); c = {**json.load(open(os.path.join(os.path.dirname(os.path.abspath(j)), c['como']))), **c} if 'como' in c else c; return c.get('zona', [0, 440, 480, 640])
    except Exception: return [0, 440, 480, 640]
X0, Y0, W, H = _zona()
def bl(a, s):                                                                                      # difuminado de caja por ejes (rápido y con decimales)
    a = np.asarray(a, np.float32); r = int(s); f = s - r
    for ax in (0, 1):
        a = np.moveaxis(a, ax, 0); n = len(a); p = np.pad(a, [(r + 2, r + 1), (0, 0)], 'edge'); c = np.cumsum(p, 0, dtype=np.float64); d = c[2 * r + 2:2 * r + 2 + n] - c[1:1 + n] if r else a.astype(np.float64)
        if f: d = d + f * (p[1:1 + n] + p[2 * r + 3:2 * r + 3 + n] if r else p[1:1 + n] + p[3:3 + n])
        a = np.moveaxis((d / (2 * r + 1 + 2 * f)).astype(np.float32), 0, ax)
    return a
def lee(v, a, d, z=(X0, Y0, W, H)):
    x, y, w, h = z; p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{a:.4f}', '-i', v, *(['-t', f'{d:.4f}'] if d else []), '-vf', f'crop={w}:{h}:{x}:{y}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=w * h * 30)
    while len(b := p.stdout.read(w * h * 3)) == w * h * 3: yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
def norma(f):                                                                                      # brillo sin la exposición: así no importa si se nubla
    g = f.astype(np.float32) @ np.array([.299, .587, .114], np.float32); g = bl(g, .8); m = bl(g, 13); return (g - m) / np.sqrt(bl((g - m) ** 2, 13) + 30)
def muestra(I, x, y):
    x = np.clip(x, 0, I.shape[1] - 1.01); y = np.clip(y, 0, I.shape[0] - 1.01); a, b = x.astype(int), y.astype(int); u, v = x - a, y - b; return I[b, a] * (1 - u) * (1 - v) + I[b, a + 1] * u * (1 - v) + I[b + 1, a] * (1 - u) * v + I[b + 1, a + 1] * u * v
q = np.arange(-24, 24.1, 2.); QX, QY = (z.ravel() for z in np.meshgrid(q, q))
def lleva(m, p): p = np.asarray(p, float); return np.stack([m[0] * p[..., 0] - m[1] * p[..., 1] + m[2], m[1] * p[..., 0] + m[0] * p[..., 1] + m[3]], -1)
def plantillas(I, P): return [(lambda t: (t - t.mean()) / (t.std() + 1e-3))(muestra(I, x + QX, y + QY)) for x, y in P]
def casa(I, PL, P, m, R, paso):
    """Un ajuste: busca cada zona ±R px alrededor de donde debería estar y saca giro+escala+corrimiento, sin hacer caso a las tapadas."""
    d = np.arange(-R, R + .01, paso); n = len(d); D, S = [], []
    for t, (x, y) in zip(PL, P):
        c = lleva(m, np.stack([x + QX, y + QY], 1)); cx, cy = lleva(m, (x, y))
        if not (8 < cx < W - 8 and 8 < cy < H - 8): D.append((0, 0)); S.append(0); continue
        dx, dy = np.meshgrid(d, d); s = muestra(I, c[None, :, 0] + dx.reshape(-1, 1), c[None, :, 1] + dy.reshape(-1, 1)); s = s - s.mean(1, keepdims=True); r = (s @ t) / (np.sqrt((s * s).sum(1)) * np.sqrt(len(t)) + 1e-3); r = r.reshape(n, n); j, i = np.unravel_index(r.argmax(), r.shape)
        sub = lambda a, b, c: 0 if a + c - 2 * b == 0 else np.clip(.5 * (a - c) / (a + c - 2 * b), -.5, .5)
        ex = sub(r[j, i - 1], r[j, i], r[j, i + 1]) if 0 < i < n - 1 else 0; ey = sub(r[j - 1, i], r[j, i], r[j + 1, i]) if 0 < j < n - 1 else 0; D.append((d[i] + ex * paso, d[j] + ey * paso)); S.append(max(0, r[j, i]))
    S = np.array(S); Q = lleva(m, P) + np.array(D); w0 = np.clip((S - .45) / .4, 0, 1) ** 2; w = w0.copy()
    if (w0 > .02).sum() < 3: return m, 0.
    for _ in range(12):
        B = np.concatenate([np.stack([P[:, 0], -P[:, 1], np.ones(len(P)), np.zeros(len(P))], 1), np.stack([P[:, 1], P[:, 0], np.zeros(len(P)), np.ones(len(P))], 1)]); y = np.concatenate([Q[:, 0], Q[:, 1]]); ww = np.concatenate([w, w]); c0 = P.mean(0)
        N = (B * ww[:, None]).T @ B; r0 = np.diag([ww.sum() * 60., ww.sum() * 60., 1e-6, 1e-6]); mm = np.linalg.solve(N + r0, (B * ww[:, None]).T @ y + r0 @ np.array(m)); e = np.linalg.norm(lleva(mm, P) - Q, axis=1); w = w0 / (1 + (e / 1.2) ** 2) ** 2
    return mm, float((w > .02).sum() + S[w > .02].mean())
def busca(I, PL, P, centro=(1., 0., 0., 0.)):
    """Primer cuadro: prueba corrimientos, giros y escalas a baja resolución y se queda con la mejor."""
    mejor = (-9, None)
    for g in np.radians(np.arange(-9, 9.1, 3)):
        for z in (.9, 1., 1.1):
            a, b = z * np.cos(g), z * np.sin(g); c = np.array([W / 2, H / 2]); base = np.array([a, b, *(c - (a * c[0] - b * c[1], b * c[0] + a * c[1]))])
            dx, dy = np.meshgrid(np.arange(-168, 169, 7.), np.arange(-168, 169, 7.)); tot = np.zeros(dx.size); num = np.zeros(dx.size)
            for t, (x, y) in zip(PL, P):
                k = slice(None, None, 5); p = lleva(base, np.stack([x + QX[k], y + QY[k]], 1)); px = p[None, :, 0] + dx.reshape(-1, 1); py = p[None, :, 1] + dy.reshape(-1, 1); ok = (px.mean(1) > 6) & (px.mean(1) < W - 6) & (py.mean(1) > 6) & (py.mean(1) < H - 6); s = muestra(I, px, py); s = s - s.mean(1, keepdims=True); tk = t[k] - t[k].mean(); r = (s @ tk) / (np.sqrt((s * s).sum(1) * (tk * tk).sum()) + 1e-3); tot += np.where(ok, np.maximum(r, 0) ** 2, 0); num += ok
            v = tot / np.maximum(num, 5); j = int(v.argmax())
            if v[j] > mejor[0]: mejor = (v[j], base + np.array([0, 0, dx.ravel()[j], dy.ravel()[j]]))
    m = mejor[1]
    for R, p in ((8, 2.), (4, 1.), (2, .5)): m, k = casa(I, PL, P, m, R, p)
    return m, k
def tramo(a):
    v, ini, n, fps, base, P, m0 = a; I0 = base; PL = plantillas(I0, P); m = np.array(m0) if m0 is not None else None; O = []
    for f in lee(v, ini / fps + .0005, (n + .5) / fps):
        I = norma(f)
        if m is None: m, k = busca(I, PL, P)
        m1, k = casa(I, PL, P, m, 7, 1.75); m1, k = casa(I, PL, P, m1, 2, .5)
        if k < 3.4: m2, k2 = busca(I, PL, P); m1, k = (m2, k2) if k2 > k else (m, k)                # se perdió (manotazo, desenfoque): vuelve a buscar
        m = m1; O.append((*m, k))
        if len(O) == n: break
    return O
def info(v): r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=r_frame_rate,nb_read_packets', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.strip().split(','); a, b = r[0].split('/'); return int(a) / int(b), int(r[1])
def homografia(o, d):
    M = []; y = []
    for (x, z), (u, v) in zip(o, d): M += [[x, z, 1, 0, 0, 0, -u * x, -u * z], [0, 0, 0, x, z, 1, -v * x, -v * z]]; y += [u, v]
    return np.append(np.linalg.solve(np.array(M, float), np.array(y, float)), 1).reshape(3, 3)
paso = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def lamina(ru, i, B=13):
    """Cuadro i del espectacular animado (grises, 1150x500), con su marco de pantalla: sin marco, la lámina blanca se perdería en la pared."""
    a = np.memmap(ru, np.uint8, 'r'); a = a.reshape(-1, 500, 1150); g = a[i % len(a)]; o = np.full((500 + 2 * B, 1150 + 2 * B), 30, np.uint8); o[:4] = 74; o[B:-B, B:-B] = np.clip(g.astype(np.float32) * .93 + 9, 0, 255); return Image.merge('RGBA', [Image.fromarray(o)] * 3 + [Image.new('L', o.shape[::-1], 255)])
def pinta(f, m, C):
    """La lona en su lugar. Hereda la luz de la pared y deja delante todo lo que no es pared."""
    F = f.astype(np.float32); g = F @ np.array([.299, .587, .114], np.float32); L = lleva(m, C['lona']); S = 3; LO = lamina(C['anim'], C['i']) if C.get('anim') else C['img']
    k = np.array([[1 / S, 0, 0], [0, 1 / S, 0], [0, 0, 1]]); v = np.array(C.get('va', (0., 0.))) * .5; nb = int(np.clip(np.hypot(*v) / 1.2, 1, 9)) ; T = 0                # barrido de la cámara: medio cuadro de obturador
    for u in (np.linspace(-.5, .5, nb) if nb > 1 else [0.]):
        q = homografia(L + v * u, [(0, 0), (LO.width, 0), (LO.width, LO.height), (0, LO.height)]) @ k; q /= q[2, 2]; x = np.asarray(LO.transform((W * S, H * S), Image.PERSPECTIVE, q.ravel()[:8].tolist(), Image.BICUBIC).resize((W, H), Image.BOX), np.float32); T = T + np.dstack([x[..., :3] * x[..., 3:] / 255, x[..., 3:]]) / nb
    al = T[..., 3] / 255; T = T[..., :3] / np.maximum(al, .02)[..., None]
    dentro = al > .9
    if dentro.sum() < 300: return np.dstack([f, np.zeros(f.shape[:2], np.uint8)]) if C.get('mascara') else f
    pr = g[dentro]; ref = np.percentile(pr, 80); col = np.median(F[dentro & (g > ref * .88)], 0)
    clave = paso(g / ref, .60, .86) * paso(45 - np.abs((F - col * (g / max(1, col @ np.array([.299, .587, .114])))[..., None])).max(-1), 0, 22)
    # lejos de la orilla derecha y de la de abajo no hay plantas: ahí solo se respeta algo realmente distinto (una mano), no las cajitas o sombras de la pared
    yy, xx = np.mgrid[0:H, 0:W]; e0, e1 = L[1], L[2]; der = (xx - (e0[0] + (e1[0] - e0[0]) * (yy - e0[1]) / max(1, e1[1] - e0[1]))) ; aba = yy - (L[3][1] + (L[2][1] - L[3][1]) * (xx - L[3][0]) / max(1, L[2][0] - L[3][0])); libre = paso(-der, 58, 84) * paso(-aba, 26, 44); suelta = paso(g / ref, .22, .42) * paso(80 - np.abs((F - col * (g / max(1, col @ np.array([.299, .587, .114])))[..., None])).max(-1), 0, 30); clave = clave * (1 - libre) + np.maximum(clave, suelta) * libre; clave = bl(clave, .5)     # pared = clara y de su mismo color; hoja, columna o mano = no
    luz = np.clip(bl(np.where(clave > .8, g, ref), 9) / ref, .82, 1.1)[..., None]; A = (al * clave)[..., None]; T = T * luz * C['luz'] + C['bruma'] * (col - T * C['luz']) * 1.; r = np.random.default_rng(int(abs(m[2]) * 91) % 99991).normal(0, 1.5, g.shape)[..., None]
    R = np.clip(F * (1 - A) + (T + r) * A, 0, 255).astype(np.uint8); return np.dstack([R, (A * 255).astype(np.uint8)]) if C.get('mascara') else R
def _pinta(a): return pinta(*a)
def carga(j):
    c = json.load(open(j)); D = os.path.dirname(os.path.abspath(j)); ru = lambda p: os.path.expanduser(p) if p.startswith(('/', '~')) else os.path.join(D, p)
    if 'como' in c: o, _ = carga(ru(c['como'])); c = {**{k: v for k, v in o.items() if k not in ('video', 'desde', 'hasta', 'ref')}, **c, 'ref': o['ref']}; c['video'] = ru(json.load(open(j))['video'])
    else: c['video'] = ru(c['video']); f = next(lee(c['video'], c['base'], .2)); c['ref'] = norma(f); c['puntos'] = np.array(c['puntos'], float) - (X0, Y0); c['lona'] = np.array(c['lona'], float) - (X0, Y0)
    if c.get('anim'): c['anim'] = ru(c['anim'])
    c['img'] = c['img'] if 'img' in c else None if c.get('anim') else Image.open(ru(c['lona_png'])).convert('RGBA'); c.setdefault('fase', 0.); c.setdefault('luz', .97); c.setdefault('bruma', .10); return c, D
if __name__ == '__main__':
    C, D = carga(sys.argv[1]); cua = lambda k: int((k / fps + C['fase']) * 30 + .01)          # qué cuadro del espectacular toca en el cuadro k de la toma
    v = C['video']; fps, N = info(v); a = int(C.get('desde', 0) * fps); b = min(N, int(C.get('hasta', 1e9) * fps)); P = C['puntos']
    if '--prueba' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--prueba') + 1].split(',')]; PL = plantillas(C['ref'], P); o = Image.new('RGB', (len(ts) * (W + 4), H * 2 + 4)); d = ImageDraw.Draw(o)
        with Pool(min(7, len(ts))) as p: R = p.map(tramo, [(v, round(t * fps), 1, fps, C['ref'], P, None) for t in ts])
        for i, (t, r) in enumerate(zip(ts, R)):
            f = next(lee(v, round(t * fps) / fps + .0005, .2)); m = r[0][:4]; x = i * (W + 4); im = Image.fromarray(f); dd = ImageDraw.Draw(im); [dd.ellipse([*(lleva(m, p) - 4), *(lleva(m, p) + 4)], outline='lime', width=2) for p in P]; dd.polygon([tuple(z) for z in lleva(m, C['lona'])], outline='red'); o.paste(im, (x, 0)); o.paste(Image.fromarray(pinta(f, m, {**C, 'mascara': False, 'i': cua(round(t * fps))})), (x, H + 4)); d.text((x + 6, 6), f'{t} s · {r[0][4]:.1f}', fill='yellow', font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 22)); print(t, np.round(m, 3).tolist(), round(r[0][4], 2))
        o.save(sys.argv[sys.argv.index('--prueba') + 2], quality=92); sys.exit()
    n = b - a; k = 7; cor = [a + n * i // k for i in range(k + 1)]
    with Pool(k) as p:
        PI = sys.argv[2] + '.npy'
        if os.path.exists(PI) and '--seguir' not in sys.argv and len(np.load(PI)) == n: M4 = np.load(PI); print(n, 'cuadros, seguimiento ya hecho')
        else:
            M = np.array([x for r in p.map(tramo, [(v, cor[i], cor[i + 1] - cor[i], fps, C['ref'], P, None) for i in range(k)]) for x in r]); q = M[:, 4]; mal = q < 3.4; ix = np.arange(len(M))
            for j in range(4): M[mal, j] = np.interp(ix[mal], ix[~mal], M[~mal, j])
            c = np.array([lleva(x[:4], C['lona'].mean(0)) for x in M]); tem = np.abs(np.diff(c, n=2, axis=0)).max(1); s = np.array([1, 2, 1.]) / 4
            M4 = np.stack([np.convolve(np.pad(np.array([np.median(M[max(0, i - 1):i + 2, j]) for i in ix]), 1, 'edge'), s, 'valid') for j in range(4)], 1); np.save(PI, M4); print(f'{n} cuadros, sin seguir {int(mal.sum())}, zonas {np.median(q):.1f}, sacudida de la cámara {np.percentile(tem, 95):.2f} px')
        T = sys.argv[2] + '.zona.mkv'; TM = sys.argv[2].rsplit('.', 1)[0] + '-lona.mkv'; mk = bool(C.get('mascara')); ce = lambda pf, sal: subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', pf, '-s', f'{W}x{H}', '-r', f'{fps:.6f}', '-i', '-', *sal], stdin=subprocess.PIPE)
        w = ce('rgb24', ['-c:v', 'libx264rgb', '-qp', '0', '-preset', 'ultrafast', T]); wm = ce('gray', ['-c:v', 'ffv1', TM]) if mk else None
        cen = np.array([lleva(x, C['lona'][1:3].mean(0)) for x in M4]); va = np.gradient(cen, axis=0) if len(cen) > 1 else cen * 0
        for r in p.imap(_pinta, ((f, m, {**{x: C[x] for x in ('lona', 'img', 'luz', 'bruma')}, 'va': tuple(z), 'mascara': mk, 'anim': C.get('anim'), 'i': cua(a + j)}) for j, (f, m, z) in enumerate(zip(lee(v, a / fps + .0005, (n + .5) / fps), M4, va))), 8):
            w.stdin.write(np.ascontiguousarray(r[..., :3]).tobytes())
            if mk: wm.stdin.write(np.ascontiguousarray(r[..., 3]).tobytes())
        for x in (w, wm):
            if x: x.stdin.close(); x.wait()
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{a / fps:.4f}', '-i', v, '-i', T, '-filter_complex', f'[0:v]format=gbrp[b];[1:v]format=gbrp[c];[b][c]overlay={X0}:{Y0}:format=gbrp:shortest=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]', '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-g', '15', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', sys.argv[2]], check=True); os.remove(T); print('LISTO', sys.argv[2])
