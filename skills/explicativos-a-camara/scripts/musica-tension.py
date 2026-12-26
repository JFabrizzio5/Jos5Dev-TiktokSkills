"""Música de tensión ORIGINAL (hecha en código, sin muestras de nadie) amarrada a sus palabras, y mezcla final con la voz al frente. No vuelve a renderizar: cambia solo el audio.
Regla (reel de itsruiz.jr, 26-dic): tono que sube antes de lo importante · silencio total justo en el remate, así su voz se siente más fuerte · nada de música pareja «corporativa».
Uso: python musica-tension.py video.mp4 voz.wav palabras.json partitura.json salida.mp4 [efectos.wav]
  palabras.json [["¿Y", 0.1], ["si", 0.22], …] (segundo en que empieza cada palabra) · partitura.json [["momento", "tipo"], …]. Necesita ffmpeg, numpy y scipy.
momento: segundos, o "palabra" / "palabra#2" / "palabra+0.3". tipos: tic, vacio, pulso, pulso2, sube, cierre (duran hasta el siguiente), silencio, golpe, golpazo (sueltos: no cortan la sección)."""
import json, re, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
ENT, VOZ, PAL, PAR, SAL = sys.argv[1:6]; EFE = sys.argv[6] if len(sys.argv) > 6 else None; ID = Path(ENT).stem; SR = 48000; rng = np.random.default_rng(7); MUSICA_DB = -17      # música contra la voz
D = {'P': json.loads(Path(PAL).read_text())}; G = json.loads(Path(PAR).read_text()); DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', ENT], capture_output=True, text=True, check=True).stdout); N = int(DUR * SR)
lim = lambda x: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', x.lower()).encode('ascii', 'ignore').decode())
def seg(q):
    if not isinstance(q, str): return float(q)
    m = re.match(r'^(.*?)(?:#(\d+))?([+-][\d.]+)?$', q); W = [lim(w) for w in m[1].split()]; k = int(m[2] or 1); P = D['P']
    for i in range(len(P) - len(W) + 1):
        if all(lim(P[i + j][0]) == w for j, w in enumerate(W)):
            k -= 1
            if not k: return P[i][1] + float(m[3] or 0)
    raise SystemExit(f'{ID}: no encontré «{q}»')
hz = lambda n: 440 * 2 ** ((n - 69) / 12); fil = lambda x, a, b=None: sosfilt(butter(2, [a, b] if b and a else (b or a), 'band' if b and a else ('low' if b else 'high'), fs=SR, output='sos'), x)
t_ = lambda d: np.arange(int(d * SR)) / SR
def sierra(f, d, corte, det=0.): t = t_(d); y = np.zeros(len(t)); k = 1; f = f * 2 ** (det / 1200); fa = rng.uniform(0, 6.28); [y.__iadd__(np.sin(2 * np.pi * f * k * t + fa * k) / k / (1 + (f * k / corte) ** 4)) for k in range(1, max(2, int(corte * 2.2 / f)))]; return y
def acorde(ns, d, corte=700, at=.6, re=.4):                    # colchón ancho y desafinado
    t = t_(d); e = np.minimum(1, t / at) * np.minimum(1, (d - t) / re); return np.stack([sum(sierra(hz(n), d, corte, x) for n in ns for x in dd) for dd in ((-7, 3), (6, -4))], 1) * e[:, None] / len(ns) * .3
def bajo(n, d): t = t_(d); return sum(np.sin(2 * np.pi * hz(n) * k * t) / k ** .8 * np.exp(-t * (5 + 4.5 * k)) for k in range(1, 9)) * np.minimum(1, t / .004)
def campana(n, d=1.6): t = t_(d); f = hz(n); return np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 7) * np.sin(2 * np.pi * f * 3.01 * t)) * np.exp(-t * 3.4) * np.minimum(1, t / .003)
def bombo(): t = t_(.32); return np.sin(2 * np.pi * (46 * t + 85 * .035 * (1 - np.exp(-t / .035)))) * np.exp(-t * 11)
def tic(f=2600): t = t_(.05); return (np.sin(2 * np.pi * f * t) * .5 + rng.standard_normal(len(t)) * .4) * np.exp(-t * 120)
def aro(): t = t_(.14); return fil(rng.standard_normal(len(t)), 1500, 6500) * np.exp(-t * 34)
def boom(f=1.): t = t_(2.4); y = np.sin(2 * np.pi * (34 * t + 72 * .09 * (1 - np.exp(-t / .09)))) * np.exp(-t * 2.3); r = fil(rng.standard_normal(len(t)), 60, 900) * np.exp(-t * 7) * .55; m = sum(sierra(hz(n), 2.4, 900 * f) for n in (38, 45, 50)) * np.exp(-t * 3.2) * .16 * f; return np.tanh((y + r + m) * 1.5) * .8
ir = np.stack([fil(rng.standard_normal(int(2.1 * SR)), 180, 5200) * np.exp(-t_(2.1) * 3.1) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
seco, eco = np.zeros((N + SR * 4, 2)), np.zeros((N + SR * 4, 2)); GO = np.zeros((N + SR * 4, 2))
def pon(x, t, g=1., pan=0., rev=0., b=None):
    b = seco if b is None else b; i = max(0, int(t * SR)); x = x if x.ndim == 2 else np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1); x = x[:max(0, len(b) - i)]; b[i:i + len(x)] += x * g
    if rev: eco[i:i + len(x)] += x * g * rev
E = sorted([(max(0, seg(a)), b) for a, b in G]); BLO = ('tic', 'vacio', 'pulso', 'pulso2', 'sube', 'cierre', 'silencio'); S = [(a, b) for a, b in E if b in BLO]; S = [(a, (S[i + 1][0] if i + 1 < len(S) else DUR), b) for i, (a, b) in enumerate(S)]
BPM = 104; q = 60 / BPM; AC = [(38, (50, 57, 60, 65)), (34, (50, 58, 62, 65)), (41, (48, 57, 60, 65)), (36, (48, 55, 64, 67))]; CI = [(41, (53, 57, 60, 65)), (36, (52, 55, 60, 64)), (38, (53, 57, 62, 65)), (34, (50, 58, 62, 65))]; pos = 0
for a, b, k in S:
    d = b - a
    if k == 'silencio': continue
    if k in ('tic', 'vacio'):
        pon(acorde((38, 45, 50) if k == 'tic' else (38, 45, 51), d, 420, .25 if a < .1 else .7, .12), a, .8, rev=.3)
        for i in range(int(d / (q / 2)) + 1): pon(tic(2600 if i % 2 == 0 else 1900), a + i * q / 2, .20 if k == 'tic' else .12, .35 if i % 2 else -.35, .5)
        if k == 'vacio': [pon(campana(n), a + .2 + i * q * 2, .11, rev=1.2) for i, n in enumerate((74, 75, 69, 74, 75, 69)) if .2 + i * q * 2 < d - .4]
    if k in ('pulso', 'pulso2', 'cierre'):
        n = int(np.ceil(d / (q / 2)))
        for i in range(n):
            r, A = (CI if k == 'cierre' else AC)[(i // 8) % 4]; t = a + i * q / 2; g = min(1, (b - t) / .05)
            pon(bajo(r + (12 if i % 8 in (3, 6) else 0), q * .9), t, .42 * (1 if i % 2 == 0 else .7) * g)
            if i % 2 == 0: pon(bombo(), t, .5 if i % 4 == 0 else .32)
            if i % 4 == 2: pon(aro(), t, .22 if k != 'pulso' else .13, rev=.35)
            pon(tic(5200), t, .09, .4 if i % 2 else -.4)
            if i % 8 == 0: pon(acorde(A, min(q * 4 + .15, b - t), 620 if k == 'pulso' else 950, .06, .12), t, .62, rev=.3)
            if k != 'pulso' or i % 2 == 0: pon(campana(A[(i * 3 + i // 8) % 4] + 12), t, .12 if k == 'pulso' else .10, (-.5, .5)[i % 2], .8)
    if k == 'sube':                                             # tono que sube una octava, tiembla cada vez más rápido y se corta en seco
        t = t_(d); u = t / d; y = np.zeros((len(t), 2))
        for j, (n, x) in enumerate(((50, -6), (50, 7), (57, 4), (62, -5), (65, 5))):
            f = hz(n) * 2 ** (u ** 1.7 + x / 1200); ph = 2 * np.pi * np.cumsum(f) / SR; w = sum(np.sin(ph * h) / h / (1 + (h / (1.5 + 7 * u)) ** 3) for h in range(1, 9)); y[:, j % 2] += w; y[:, 1 - j % 2] += w * .45
        z = rng.standard_normal(len(t)); z = fil(z, 700, 3200) * (1 - u) + fil(z, 3000, 9500) * u; tr = 1 - .55 * u * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(5 + 13 * u ** 2) / SR)); y = (y * .16 + (z * .22 * u)[:, None]) * (.10 + .9 * u ** 1.8)[:, None] * tr[:, None] * np.minimum(1, t / .05)[:, None]; pon(y, a, 1.25, rev=.15)
        s = a; v = q                                            # latido que se acelera
        while s < b - .06: pon(bombo(), s, .22 + .3 * (s - a) / d); s += v; v = max(q / 4, v * .84)
for a, k in E:
    if k in ('golpe', 'golpazo'): x = boom(1 if k == 'golpazo' else .5); g = 1. if k == 'golpazo' else .55; pon(x, a - .005, g, b=GO); pon(x[:int(.5 * SR)], a - .005, g * .5, b=eco)
hum = np.stack([fftconvolve(eco[:, c], ir[:, c])[:len(eco)] for c in (0, 1)], 1) * .5; mus = seco + hum
gate = np.ones(len(mus))                                        # silencio de verdad: también se calla la cola
for a, b, k in S:
    if k == 'silencio': i, j = int(a * SR), int(b * SR); f = int(.035 * SR); gate[i:i + f] = np.linspace(1, 0, f); gate[i + f:j] = 0
mus = (mus * gate[:, None])[:N]; GO = GO[:N]; F = np.fft.rfftfreq(N, 1 / SR); hue = 1 / np.sqrt(1 + (38 / np.maximum(F, 1)) ** 6) * (1 - .5 * np.exp(-(np.log2(np.maximum(F, 1) / 2200) / 1.0) ** 2)); mus = np.stack([np.fft.irfft(np.fft.rfft(mus[:, c]) * hue, N) for c in (0, 1)], 1)
# ── voz al frente: limpia graves, quita caja, da presencia y aire, comprime en dos pasos
AF = 'highpass=f=80,equalizer=f=300:t=q:w=1.1:g=-2.5,equalizer=f=140:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1:g=3.5,highshelf=f=8500:g=2.5,deesser=i=0.35,acompressor=threshold=-30dB:ratio=3:attack=5:release=90:makeup=2.5,acompressor=threshold=-18dB:ratio=4:attack=2:release=60:makeup=1.6'
lee = lambda *x: np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', *x, '-f', 'f32le', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
v0 = lee('-i', VOZ, '-ac', '1'); v = lee('-i', VOZ, '-af', AF, '-ac', '1'); aj = lambda x: np.pad(x, (0, max(0, N - len(x))))[:N]; v0, v = aj(v0), aj(v)
def nivel(x): h = SR // 20; e = np.sqrt((x[:N // h * h].reshape(-1, h) ** 2).mean(1)); return np.sqrt((e[e > e.max() * .15] ** 2).mean())
v *= .17 / nivel(v); fx = aj(lee('-i', EFE, '-ac', '1')) if EFE else np.zeros(N)
env = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); hab = np.clip(env / .06, 0, 1); k = 480; h2 = hab[::k]; s = np.zeros_like(h2); z = 0
for i, x in enumerate(h2): z += (x - z) * (.5 if x > z else .06); s[i] = z
hab = np.interp(np.arange(N), np.arange(len(s)) * k, s); VM = 10 ** (MUSICA_DB / 20)
mus *= .17 * VM / np.sqrt((mus[np.abs(mus).max(1) > 1e-3] ** 2).mean()); GO *= .17 * 10 ** (-3 / 20) / np.sqrt((GO[np.abs(GO).max(1) > .02] ** 2).mean() + 1e-9) * .8
y = v[:, None] + mus * (1.5 - .5 * hab)[:, None] + GO * (1 - .5 * hab)[:, None] + fx[:, None] * .62 * (1 - .4 * hab)[:, None]; fin = np.minimum(1, (N - np.arange(N)) / (.5 * SR)); y = v[:, None] + (y - v[:, None]) * fin[:, None]
Path('/tmp/dt.f32').write_bytes(y.astype(np.float32).tobytes()); I = lambda f: float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-nostdin', '-nostats', '-hide_banner', *f, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
g = -12 - I(['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/dt.f32'])
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', ENT, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '/tmp/dt.f32', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=50:level=0,aresample={SR}', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', SAL], check=True)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); on = hab > .5; print(ID, 'voz sobre música %.1f dB (hablando)' % (db(v[on]) - db((mus * (1.5 - .5 * hab)[:, None])[on])), '· final', I(['-i', SAL, '-vn']), 'LUFS'); print('  '.join(f'{a:.2f}–{b:.2f} {k}' for a, b, k in S)); print('golpes', [(round(a, 2), k) for a, k in E if 'golp' in k])
