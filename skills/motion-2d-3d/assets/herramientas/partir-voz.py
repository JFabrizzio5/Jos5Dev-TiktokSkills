"""Parte en líneas la voz de ElevenLabs (una generación de corrido por anuncio) y escoge entre las dos versiones la que dice el texto completo y
con mejor entonación. Entrada: audio/cine/alberto/<id>-v1.mp3 y -v2.mp3. Salida: audio/cine/<id>-NN.wav. Uso: partir-voz.py [--v2 id,id] <id> …"""
import sys, re, json, subprocess, os, difflib, unicodedata, warnings; warnings.filterwarnings('ignore')
from pathlib import Path
import numpy as np, librosa, soundfile as sf
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / 'anuncios/cine'), str(R / 'audio/cine')]
from alberto import A; from tono import mide
NUM = {'84': 'ochenta y cuatro', '40': 'cuarenta', '100': 'cien', '10.000': 'diez mil', '10,000': 'diez mil', '11': 'once', '1': 'uno', '2': 'dos', '3': 'tres', '4': 'cuatro', '5': 'cinco', '6': 'seis'}
num = lambda s: re.sub(r'\d[\d.,]*\d|\d', lambda m: NUM.get(m[0], m[0]), s)
nor = lambda s: re.sub(r'[^a-z0-9ñ ]', '', unicodedata.normalize('NFD', num(s.lower()).replace('…', ' ').replace('|', ' ')).encode('ascii', 'ignore').decode()).split()
def pals(p):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(p), '-ar', '16000', '-ac', '1', '/tmp/pv.wav'])
    subprocess.run(['whisper-cli', '-m', os.path.expanduser('~/.cache/whisper-cpp/ggml-large-v3-turbo.bin'), '-l', 'es', '-np', '-ml', '1', '-sow', '-ojf', '-of', '/tmp/pv', '/tmp/pv.wav'], capture_output=True)
    return [(nor(s['text'])[0], s['offsets']['from'] / 1000, s['offsets']['to'] / 1000) for s in json.load(open('/tmp/pv.json', errors='ignore'))['transcription'] if nor(s['text'])]
forz = {}; arg = sys.argv[1:]
while arg and arg[0] in ('--v1', '--v2'): forz.update({i: int(arg[0][3]) for i in arg[1].split(',')}); arg = arg[2:]
for ident in arg or A:
    lin = [x for x in A[ident] if isinstance(x, str)]; objetivo = [w for l in lin for w in nor(l)]; mejor = []
    for v in (1, 2):
        p = R / f'audio/cine/alberto/{ident}-v{v}.mp3'; w = pals(p); sim = difflib.SequenceMatcher(None, objetivo, [a for a, _, _ in w], autojunk=False); x, sr = librosa.load(str(p), sr=44100)
        mapa = {b.a + k: b.b + k for b in sim.get_matching_blocks() for k in range(b.size)}; h = sr // 100; e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); n, lims = 0, [0.0]
        for l in lin[:-1]:     # frontera = centro del silencio más largo cerca del cambio de línea
            n += len(nor(l)); j = next((mapa[n + d] for d in range(0, 4) if n + d in mapa), None); i = next((mapa[n - 1 - d] for d in range(0, 4) if n - 1 - d in mapa), None)
            a = max(lims[-1] + 0.2, (w[i][1] if i is not None else w[j][1] - 1.5)); b = (w[j][1] if j is not None else a + 2) + 0.45; q = e[int(a * 100):int(b * 100)] < max(.004, e.max() * .02); r = []; s0 = None
            for k, on in enumerate(list(q) + [False]):
                if on and s0 is None: s0 = k
                if not on and s0 is not None: r.append((k - s0, s0, k)); s0 = None
            m0 = e[int(a * 100):max(int(a * 100) + 1, int(b * 100))]; k0 = int(np.argmin(np.convolve(m0, np.ones(5) / 5, 'same'))) if len(m0) else 0; g = max(r) if r else (1, k0, k0)   # sin silencio claro: el punto más quedo
            lims.append(a + (g[1] + g[2]) / 200)
        lims.append(len(x) / sr); y = librosa.resample(x, orig_sr=sr, target_sr=16000); ts = [mide(y[int(a * 16000):int(b * 16000)], 16000) for a, b in zip(lims, lims[1:])]
        malas = [i + 1 for i, (l, t) in enumerate(zip(lin, ts)) if t and (t['fin'] < 0 if l.rstrip('.').endswith('?') else t['fin'] > 1.5)]; mejor.append((len(malas) * .05 - sim.ratio(), v, x, sr, lims, ts, malas, ' '.join(a for a, _, _ in w), sim.ratio()))
    m = next(q for q in mejor if q[1] == forz[ident]) if ident in forz else min(mejor, key=lambda q: q[0]); _, v, x, sr, lims, *_ = m
    for q in mejor: print(ident, f'v{q[1]}', 'ELEGIDA' if q[1] == v else '', f'texto {q[8]:.3f}', 'fin', [t and t['fin'] for t in q[5]], 'suben', q[6]); (print('   oye:', q[7]) if q[8] < 1 else None)
    for i, (a, b) in enumerate(zip(lims, lims[1:])): sf.write(R / f'audio/cine/{ident}-{i + 1:02d}.wav', x[int(a * sr):int(b * sr)], sr)
