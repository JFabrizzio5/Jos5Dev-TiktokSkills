"""Junta las frases, los tiempos y los efectos. Lee guiones/<id>.json, voz/<id>-NN.wav y voz/<id>-filas.json; escribe src/<id>.json y voz/<id>.wav (-14 LUFS).
Uso: python herramientas/armar.py <id>
En el guion: «hueco» = pausa entre frases, «cierre» = segundos mínimos de la última, «pitidos» = [[frase, desde, hasta]] dentro de la frase,
«sonidos» = [[nombre, frase, renglón, segundos extra]]. Los efectos se sintetizan aquí: no usan archivos con licencia."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
R = Path(__file__).resolve().parent.parent; SR = 48000; ident = sys.argv[1]; G = json.loads((R / f'guiones/{ident}.json').read_text()); FR = G['frases']; V = R / 'voz'
def lee(p): return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
filas = json.loads((V / f'{ident}-filas.json').read_text()); assert len(filas) == len(FR), 'El guion cambió: vuelve a correr pausas.py'
for k, (f, o) in enumerate(zip(FR, filas)):
    r = f[0].split('|'); assert len(r) == len(o), f'Frase {k}: cambió de renglones; vuelve a correr pausas.py'
    if not any(f[2] in q for q in r): print(f'ojo: en la frase {k} la palabra clave «{f[2]}» está partida entre renglones')
    for q in r:
        if len(q) > 27: print(f'ojo: renglón largo en la frase {k}: {q}')
t = .12; T = []; X = []
for k in range(len(FR)):
    x = lee(V / f'{ident}-{k + 1:02d}.wav'); x *= .1 / max(1e-6, np.sqrt((x[abs(x) > .01] ** 2).mean())); d = max(len(x) / SR, G.get('cierre', 4.2) if k == len(FR) - 1 else 0)
    X.append(x); T.append((t, t + d)); t += d + G.get('hueco', .28)
dur = round(T[-1][1] + 1.6, 2); N = int(dur * SR) + 1; v = np.zeros(N); m = np.zeros(N); W = lambda k, i: T[k][0] + filas[k][i]
for (a, _), x in zip(T, X): i = int(a * SR); v[i:i + len(x)] += x
for k, a, b in G.get('pitidos', []):
    i, j = int((T[k][0] + a) * SR), int((T[k][0] + b) * SR); q = np.arange(j - i) / SR; v[i:j] = .16 * np.sin(2 * np.pi * 1000 * q) * np.minimum(1, np.minimum(q, q[::-1]) / .006)
h = SR // 30; e = np.sqrt((v[:N // h * h].reshape(-1, h) ** 2).mean(1)); e = np.convolve(e, [.25, .5, .25], 'same'); e = np.clip(e / np.percentile(e[e > .01], 90), 0, 1)     # mueve al avatar con la voz
(R / f'src/{ident}.json').write_text(json.dumps({'dur': dur, 'frases': [[-.35 if k == 0 else round(T[k][0], 3), round(T[k][1], 3), *FR[k][:3]] for k in range(len(FR))], 'env': [round(float(q), 2) for q in e], 'filas': [[round(T[k][0] + q, 3) for q in o] for k, o in enumerate(filas)]}, ensure_ascii=False))
rng = np.random.default_rng(3)
def pon(x, t, db): i = max(0, int(t * SR)); x = x[:max(0, N - i)]; m[i:i + len(x)] += x * 10 ** (db / 20)
def nota(f, d=.12): q = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * q) + .3 * np.sin(4 * np.pi * f * q)) * np.minimum(1, q / .004) * np.exp(-q * 5 / d)
def aire(d=.5): n = int(d * SR); q = np.linspace(0, 1, n); return np.convolve(rng.normal(size=n), np.ones(24) / 24, 'same') * np.sin(np.pi * q) ** 2 * 3
def suena(n, t):
    if n == 'pop': pon(nota(520, .09), t, -27)
    elif n == 'toque': pon(nota(1900, .03), t, -22); pon(nota(180, .06), t, -22)
    elif n == 'bien': pon(nota(784, .16), t, -26); pon(nota(1175, .3), t + .1, -26)
    elif n == 'mal': pon(nota(220, .24), t, -23); pon(nota(165, .3), t + .12, -23)
    elif n == 'sello': pon(nota(659, .14), t, -25); pon(nota(988, .22), t + .1, -25)      # siempre igual: anuncia «¿Cómo lo revisas?»
    elif n == 'aire': pon(aire(), t - .1, -30)
    else: raise SystemExit(f'No conozco el sonido «{n}»')
for n, k, i, *ex in G.get('sonidos', []): suena(n, W(k, i) + (ex[0] if ex else 0))
tmp = V / f'{ident}-mezcla.wav'; sf.write(tmp, (v + m).clip(-1, 1), SR)
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(tmp), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', str(SR), '-ac', '2', str(V / f'{ident}.wav')], check=True); tmp.unlink(); print(ident, dur, 's')
