"""Aprieta las pausas largas y mide a qué segundo empieza cada renglón del subtítulo (necesita whisper-cli).
Lee voz/<id>-frases/<id>-NN.wav; escribe voz/<id>-NN.wav y voz/<id>-filas.json. Uso: python herramientas/pausas.py <id> [pausa máxima en s]
Modelo: variable WHISPER_MODELO (por omisión ~/.cache/whisper-cpp/ggml-large-v3-turbo.bin)"""
import difflib, json, os, re, subprocess, sys, tempfile, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, soundfile as sf
R = Path(__file__).resolve().parent.parent; A = R / 'voz'; ident = sys.argv[1]; src = A / f'{ident}-frases'; TOPE = float(sys.argv[2]) if len(sys.argv) > 2 else .28
G = json.loads((R / f'guiones/{ident}.json').read_text()); FR = G['frases']; LIBRES = set(G.get('pausas_libres', []))      # frases con una pausa actuada que no se toca
nor = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
NUM = {'20': 'veinte', '10': 'diez'}; d = Path(tempfile.mkdtemp())
def silencios(x, sr, mn):
    h = sr // 100; e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); q = e < 10 ** (-38 / 20); o = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) * .01 >= mn: o.append((i * h, j * h))
            i = j
        else: i += 1
    return o
def frase(k):
    x, sr = sf.read(src / f'{ident}-{k + 1:02d}.wav'); x = x if x.ndim == 1 else x.mean(1)
    if k not in LIBRES:
        for a, b in reversed(silencios(x, sr, TOPE + .04)):
            if a == 0 or b >= len(x) - sr // 50: continue
            c = a + int(TOPE * sr / 2); f = b - int(TOPE * sr / 2); n = sr // 200; r = np.linspace(0, 1, n)
            x = np.concatenate([x[:c - n], x[c - n:c] * (1 - r) + x[f - n:f] * r, x[f:]])
    sf.write(A / f'{ident}-{k + 1:02d}.wav', x, sr); w = d / f'{k}.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(A / f'{ident}-{k + 1:02d}.wav'), '-af', 'adelay=200', '-ar', '16000', '-ac', '1', str(w)], check=True)
    subprocess.run(['whisper-cli', '-m', os.path.expanduser(os.environ.get('WHISPER_MODELO', '~/.cache/whisper-cpp/ggml-large-v3-turbo.bin')), '-l', 'es', '-np', '-ml', '1', '-sow', '-oj', '-of', str(d / str(k)), '-f', str(w)], capture_output=True, check=True)
    W = [(q['offsets']['from'] / 1000 - .2, NUM.get(nor(q['text']), nor(q['text']))) for q in json.loads((d / f'{k}.json').read_text())['transcription'] if nor(q['text'])]
    fil = FR[k][0].split('|'); P = [(i, nor(w)) for i, r in enumerate(fil) for w in r.split() if nor(w)]; dur = len(x) / sr
    m = {}
    for bl in difflib.SequenceMatcher(None, [p[1] for p in P], [w[1] for w in W], autojunk=False).get_matching_blocks():
        for q in range(bl.size): m[bl.a + q] = W[bl.b + q][0]
    S = [(a / sr, b / sr) for a, b in silencios(x, sr, .16)]; out = []
    for i in range(len(fil)):
        j = next(n for n, p in enumerate(P) if p[0] == i)
        t = 0. if i == 0 else m.get(j)
        if t is None: t = dur * sum(map(len, fil[:i])) / sum(map(len, fil))
        if i:
            for a, b in S:
                if a - .06 <= t <= b + .16: t = b - .03
            t = max(t, out[-1] + .15)
        out.append(round(min(t, dur - .1), 3))
    return dur, out
with ThreadPoolExecutor(2) as ex: L = list(ex.map(frase, range(len(FR))))
(A / f'{ident}-filas.json').write_text(json.dumps([o for _, o in L]))
for k, (du, o) in enumerate(L): print(k, round(du, 2), list(zip(FR[k][0].split('|'), o)))
