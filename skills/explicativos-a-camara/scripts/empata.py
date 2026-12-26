"""¿En qué segundo de cada video del celular cae cada toma del micrófono? Primero compara envolventes y luego afina con correlación (error menor a 10 ms).
Uso: python empata.py <carpeta con .wav de los videos> <carpeta con .wav de las tomas>   (necesita numpy, scipy y soundfile)
Antes: ffmpeg -i VIDEO.MOV -vn -ac 1 -ar 16000 videos/VIDEO.wav · Salida: empate.json {toma: {video, t}}"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, correlate, resample_poly, sosfilt
V0, T = Path(sys.argv[1]), Path(sys.argv[2]); sr = 16000; bp = butter(4, [200, 3500], 'band', fs=sr, output='sos')
E = lambda x: np.log(np.sqrt((x[:len(x) // 160 * 160].reshape(-1, 160) ** 2).mean(1)) + 1e-4); Z = lambda e: (e - e.mean()) / (e.std() + 1e-9)
V = {p.stem: sosfilt(bp, sf.read(p, dtype='float32')[0]) for p in sorted(V0.glob('*.wav'))}; R = {}
for f in sorted(T.glob('*.wav')):
    x, s = sf.read(f, dtype='float32'); x = sosfilt(bp, resample_poly(x if x.ndim == 1 else x.mean(1), sr, s)); mej = (-1.,)
    for k, v in V.items():
        if len(v) < len(x): continue
        c = correlate(Z(E(v)), Z(E(x)), 'valid', method='fft') / (len(x) // 160); i = int(c.argmax())
        if c[i] > mej[0]: mej = (float(c[i]), k, i / 100)
    if len(mej) < 3: print(f.stem, 'sin video'); continue
    _, k, t = mej; P = []
    for p in (.15, .5, .85):                 # tres puntos: si no coinciden, los relojes se separan o no es ese video
        n = int(p * len(x)); y = x[n:n + sr * 6]; a = max(0, int((t - 1) * sr) + n); c = np.abs(correlate(V[k][a:a + len(y) + 2 * sr], y, 'valid', method='fft')); P.append(round((a + int(c.argmax()) - n) / sr, 4))
    R[f.stem] = {'video': k, 't': P[1], 'puntos': P}; print(f.stem, R[f.stem])
(V0 / 'empate.json').write_text(json.dumps(R, indent=1))
