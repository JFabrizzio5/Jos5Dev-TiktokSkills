"""Voz guía local para esqueletos (XTTS, voz de catálogo). Cada frase se transcribe y, si no dice el texto, se repite con otra semilla.
Uso: voz-guia.py <id>[:n,n] …  → audio/cine/<id>-NN.wav y segundos por frase"""
import sys, os, re, json, difflib, subprocess, unicodedata, warnings; warnings.filterwarnings('ignore'); os.environ['COQUI_TOS_AGREED'] = '1'
from pathlib import Path
import torch; _o = torch.load; torch.load = lambda f, *a, **k: _o(f, *a, **{**k, 'weights_only': False})
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / 'anuncios/cine')); from guia import G
from TTS.api import TTS
NUM = {'1': 'uno', '2': 'dos', '3': 'tres', '4': 'cuatro', '5': 'cinco'}
nor = lambda s: [NUM.get(w, w) for w in re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower().replace('cometa equis', 'cometa x').replace('ochenta y cuatro', '84')).encode('ascii', 'ignore').decode()).split()]
def oye(p):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(p), '-ar', '16000', '/tmp/vg.wav']); return subprocess.run(['whisper-cli', '-m', os.path.expanduser('~/.cache/whisper-cpp/ggml-large-v3-turbo.bin'), '-l', 'es', '-np', '-nt', '/tmp/vg.wav'], capture_output=True, text=True).stdout
t = TTS('tts_models/multilingual/multi-dataset/xtts_v2', progress_bar=False)
for a in sys.argv[1:]:
    k, _, ns = a.partition(':'); sel = [int(x) for x in ns.split(',')] if ns else range(1, len(G[k]) + 1); d = []
    for i in sel:
        l = G[k][i - 1]; f = R / f'audio/cine/{k}-{i:02d}.wav'; mejor = (0, None)
        for sem in (7, 21, 3, 99, 42):
            torch.manual_seed(sem); t.tts_to_file(text=l, speaker='Damien Black', language='es', file_path='/tmp/vg0.wav', speed=1.04, split_sentences=False, temperature=.6)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', '/tmp/vg0.wav', '-af', 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse', '/tmp/vg1.wav']); s = difflib.SequenceMatcher(None, nor(l), nor(oye('/tmp/vg1.wav'))).ratio()
            if s > mejor[0]: mejor = (s, open('/tmp/vg1.wav', 'rb').read())
            if s > .97: break
        f.write_bytes(mejor[1]); dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout); d.append((i, round(dur, 2), round(mejor[0], 2)))
    print(k, d, flush=True)
