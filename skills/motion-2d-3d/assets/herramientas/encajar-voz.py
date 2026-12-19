"""Cambia la voz de una pieza ya renderizada sin tocar la imagen: cada oración de la voz nueva se coloca en el segundo donde empezaba la de la guía.
No estira la voz; solo alarga o acorta pausas. Entradas: audio/cine/alberto/partes/<id>-NN.wav (nueva) y audio/cine/guia-xtts/<id>-NN.wav (guía).
Uso: encajar-voz.py <id> …  → audio/cine/<id>-NN.wav; luego verbos-armar.py + cambiar-audio.sh"""
import sys, re, json, subprocess, os, unicodedata, difflib, runpy, warnings; warnings.filterwarnings('ignore')
from pathlib import Path
import numpy as np, librosa, soundfile as sf
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / 'anuncios/cine')); from guia import G
N = {'84': 'ochentaycuatro', '40': 'cuarenta', '100': 'cien', '10.000': 'diezmil', '10,000': 'diezmil', '11': 'once', '1': 'uno', '2': 'dos', '3': 'tres', '4': 'cuatro', '5': 'cinco'}
nor = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', N.get(s.strip(' .,¿?¡!'), s).lower()).encode('ascii', 'ignore').decode())
def pals(f):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(f), '-ar', '16000', '-ac', '1', '/tmp/ev.wav']); subprocess.run(['whisper-cli', '-m', os.path.expanduser('~/.cache/whisper-cpp/ggml-large-v3-turbo.bin'), '-l', 'es', '-np', '-ml', '1', '-sow', '-ojf', '-of', '/tmp/ev', '/tmp/ev.wav'], capture_output=True)
    return [(nor(s['text']), s['offsets']['from'] / 1000) for s in json.loads(Path('/tmp/ev.json').read_text(errors='ignore'))['transcription'] if nor(s['text'])]
def carga(f): y, sr = librosa.load(str(f), sr=44100); i = librosa.effects.trim(y, top_db=40)[1]; y = y[max(0, i[0] - 600):i[1] + 2600]; sf.write('/tmp/ev0.wav', y, sr); return y
def cortes(y, frases):   # segundo en que arranca cada oración después de la primera (None si no hay pausa clara). Menos de 0.15 s NO es pausa: es la t, la p o la c de una palabra, y cortar ahí la parte («da— to», 19-dic)
    sf.write('/tmp/ev1.wav', y, 44100); w = pals('/tmp/ev1.wav'); ob = [nor(x) for f in frases for x in f.split() if nor(x)]; m = difflib.SequenceMatcher(None, ob, [a for a, _ in w], autojunk=False); mp = {b.a + k: b.b + k for b in m.get_matching_blocks() for k in range(b.size)}
    h = 441; e = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)); q = np.convolve(e, np.ones(3) / 3, 'same') < max(.004, np.percentile(e, 95) * .07); sil = []; s0 = None
    for k, on in enumerate(list(q) + [False]):
        if on and s0 is None: s0 = k
        if not on and s0 is not None: (k - s0 >= 15) and sil.append((s0 / 100, k / 100)); s0 = None
    r, n, dur = [], 0, len(y) / 44100
    for f in frases[:-1]:
        n += sum(1 for x in f.split() if nor(x)); tb = w[mp[n]][1] if n in mp else dur * n / len(ob); c = [s for s in sil if abs(s[1] - tb) < .75 and s[0] > .15 and s[1] < dur - .15]; r.append(min(c, key=lambda s: abs(s[1] - tb) - (s[1] - s[0]) * .5) if c else None)
    return r
for k in sys.argv[1:]:
    V = [t for _, t in runpy.run_path(str(R / f'anuncios/cine/d2/d-{k}.py'))['C']['voz']]; avisos = []
    for i, l in enumerate(G[k], 1):
        fr = [x for x in re.split(r'(?<=[.!?…:])\s+', l.replace('Cometa Equis', 'Cometax')) if x]; a, g = carga(R / f'audio/cine/alberto/partes/{k}-{i:02d}.wav'), carga(R / f'audio/cine/guia-xtts/{k}-{i:02d}.wav'); ca, cg = cortes(a, fr), cortes(g, [x.replace('Cometax', 'Cometa x') for x in fr]); tramos, ini, dest = [], 0., 0.
        for x, z in zip(ca, cg):
            if x and z: tramos.append((ini, x[0] + min(.05, (x[1] - x[0]) / 2), dest)); ini, dest = max(x[0], x[1] - .03), z[1] - .03
        tramos.append((ini, len(a) / 44100, dest)); out, fin, mx = [], 0., 0.
        for x, z, d in tramos: p = a[int(x * 44100):int(z * 44100)].copy(); n = min(220, len(p) // 4); p[:n] *= np.linspace(0, 1, n); p[-n:] *= np.linspace(1, 0, n); t = max(d, fin + (.09 if out else 0)); mx = max(mx, t - d); out.append((t, p)); fin = t + len(p) / 44100
        tope = (V[i] - V[i - 1] - .06) if i < len(V) else 99; y = np.zeros(int(fin * 44100) + 1, np.float32)
        for t, p in out: j = int(t * 44100); y[j:j + len(p)] += p[:len(y) - j]
        if fin > tope + .12: f = fin / tope; avisos.append(f'{i}: se pasa {fin - tope:.2f}s → x{f:.2f}'); sf.write('/tmp/ev2.wav', y, 44100); subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', '/tmp/ev2.wav', '-af', f'atempo={min(f, 1.14):.3f}', '/tmp/ev3.wav']); y = sf.read('/tmp/ev3.wav')[0]
        sf.write(R / f'audio/cine/{k}-{i:02d}.wav', y, 44100); mx > .35 and avisos.append(f'{i}: desfase {mx:.2f}s')
    print(k, 'ok' if not avisos else avisos, flush=True)
