"""Segundo exacto de cada palabra, línea por línea y de una en una (en paralelo se llenaba la memoria). Uso: tiempos-finos.py voz.wav tiempos.json
tiempos.json trae {"F": [[inicio, fin], …]} de cada línea y sale con "P": [[[palabra, segundo], …], …]. Necesita whisper-cli y su modelo"""
import json, re, subprocess, sys, os
from pathlib import Path
import soundfile as sf
NUM = {'1': 'uno', '2': 'dos', '5': 'cinco', '6': 'seis', '8': 'ocho', '10': 'diez', '11': 'once', '20': 'veinte', '32': 'treinta', '40': 'cuarenta', '46': 'cuarentayseis', '48': 'cuarentayocho', '500': 'quinientos'}      # whisper escribe números; el guion los dice con letra
for voz, f in [(sys.argv[1], Path(sys.argv[2]))]:
    d = json.loads(f.read_text()); x, sr = sf.read(voz); x = x.mean(1) if x.ndim > 1 else x; P = []
    for a, b in d['F']:
        y = x[max(0, int((a - .06) * sr)):int((b + .1) * sr)]; sf.write('/tmp/tf.wav', y[::3], sr // 3); o = subprocess.run(['whisper-cli', '-m', os.path.expanduser('~/.cache/whisper-cpp/ggml-large-v3-turbo.bin'), '-l', 'es', '-np', '-ml', '1', '-sow', '-f', '/tmp/tf.wav'], capture_output=True, text=True).stdout
        P.append([[m[2].strip(), round(max(0, int(m[0]) * 60 + float(m[1])) + a - .06, 2)] for m in re.findall(r'\[00:(\d\d):([\d.]+) --> [^\]]+\][ \t]*(.*)', o) if m[2].strip()])
    d['P'] = P = [[[NUM.get(re.sub(r'\W', '', w), w), t] for w, t in l] for l in P]; f.write_text(json.dumps(d, ensure_ascii=False)); [print('  ', q, ' '.join(f'{w}@{s}' for w, s in l)) for q, l in zip(d['F'], P)]
