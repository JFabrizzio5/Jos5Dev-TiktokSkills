"""Cambia el cierre «Cometa Equis» por «Cométax» (audio/cine/marca.wav) sin mover la pregunta ni la imagen. Uso: marca-nueva.py <id>:<palabra con que empieza la pregunta> …"""
import sys, json, subprocess, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parent.parent; A = R / 'audio/cine'; J = R / 'video/src/cine/tiempos.json'; T = json.loads(J.read_text()); SR = 24000
lee = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy(); rms = lambda x: np.sqrt((x[np.abs(x) > .01] ** 2).mean())
m = lee(A / 'marca.wav')
for a in sys.argv[1:]:
    k, w = a.split(':'); t = T[k]; i = len(t['V']); f = A / f'{k}-{i:02d}.wav'; g = A / f'{k}-{i:02d}-antes.wav'
    if not g.exists(): g.write_bytes(f.read_bytes())
    x = lee(g); q = next(s for p, s in t.get('P0', t['P'])[-1] if p.startswith(w)) if isinstance(t.get('P0', t['P'])[-1], list) else 0
    n = max(0, int((q - .05) * SR)); c = x[n:].copy(); h = int(.01 * SR); c[:h] *= np.linspace(0, 1, h); b = m * rms(x) / rms(m); hue = int(.1 * SR); d = max(0, len(b) + hue - n); y = np.zeros(n + d + len(c), np.float32); ini = n + d - hue - len(b); y[ini:ini + len(b)] = b; y[n + d:] += c
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(f)], input=y.tobytes()); t.setdefault('V0', list(t['V'])); t.setdefault('P0', json.loads(json.dumps(t['P']))); t['V'][-1] = round(t['V0'][-1] + (ini - d) / SR, 3); t['P'][-1] = [[p, round(s + t['V0'][-1] - t['V'][-1], 3)] for p, s in t['P0'][-1]]; print(k, 'pregunta a', q, 'arranca en', t['V'][-1], 'fin', t['fin'])
J.write_text(json.dumps(T, ensure_ascii=False))
