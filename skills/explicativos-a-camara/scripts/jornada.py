"""Jornada de grabación: cada toma se transcribe sola y las frases que no se entendieron quedan en la lista de «repetir»."""
import json, queue, re, shutil, subprocess, tempfile, threading, time, unicodedata
from difflib import SequenceMatcher
from pathlib import Path
AQ = Path(__file__).resolve().parent; T = AQ / 'tomas'; DESDE = AQ / '.jornada'
W = shutil.which('whisper-cli') or '/opt/homebrew/bin/whisper-cli'; FF = shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg'; MOD = Path.home() / '.cache/whisper-cpp/ggml-large-v3-turbo.bin'
NUM = set('un uno una dos tres cuatro cinco seis siete diez quince veinte veintisiete catorce treinta cien doscientos cuatrocientas mil punto por ciento pesos con y'.split())
def fichas(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn'); return [w[:6] for w in re.findall(r'[a-z]+', s) if w not in NUM]
def cubre(frase, oido):
    """Qué parte de la frase se oyó en algún punto de la toma, y qué se oyó ahí."""
    a = fichas(frase); n = len(a)
    if not n: return 1., ''
    m = int(n * 1.4) + 3; mejor = (0., 0)
    for i in range(0, max(1, len(oido) - n // 2), max(1, n // 5)):
        c = sum(b.size for b in SequenceMatcher(None, a, [w for w, _ in oido[i:i + m]], False).get_matching_blocks()) / n
        if c > mejor[0]: mejor = (c, i)
    return mejor[0], ' '.join(p for _, p in oido[mejor[1]:mejor[1] + m])
def transcribe(f):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([FF, '-nostdin', '-v', 'error', '-y', '-i', str(f), '-af', 'highpass=f=60,dynaudnorm', '-ar', '16000', '-ac', '1', f'{d}/w.wav'], check=True, timeout=60)
        return subprocess.run([W, '-t', '6', '-m', str(MOD), '-l', 'es', '-np', '-nt', '-mc', '0', '-f', f'{d}/w.wav'], capture_output=True, text=True, timeout=240).stdout.strip()
def revisa(f, frases):
    txt = transcribe(f); oido = []
    for p in txt.split():
        k = fichas(p); oido += [(x, p) for x in k]
    r = []
    for t in frases:
        c, o = cubre(t, oido); r.append({'cubre': round(c, 2), 'oido': o, 'ok': c >= .5})
    return txt, r
class J:
    def __init__(s, guiones): s.g = guiones; s.q = queue.Queue(); s.pend = 0; s.l = threading.Lock(); threading.Thread(target=s.trabaja, daemon=True).start()
    def desde(s): return float(DESDE.read_text()) if DESDE.exists() else 0.
    def nueva(s, nom, d):
        with s.l: s.pend += 1
        s.q.put((nom, d))
    def frases(s, d):
        if d['id'] == 'repetir': g = {x['id']: x for x in s.g()}; return [(r['id'], int(r['f']), g[r['id']]['frases'][int(r['f'])]['t']) for r in d.get('refs', [])]
        x = next((x for x in s.g() if x['id'] == d['id']), None); return [(d['id'], i, p['t']) for i, p in enumerate(x['frases'])] if x else []
    def trabaja(s):
        while True:
            nom, d = s.q.get()
            try:
                F = s.frases(d)
                if F:
                    txt, r = revisa(T / f'{nom}.wav', [t for *_, t in F]); (T / f'{nom}.rev').write_text(json.dumps({'id': d['id'], 'pico': d.get('pico'), 'dur': d.get('dur'), 'texto': txt, 'frases': [{'id': a, 'f': b, 't': t, **z} for (a, b, t), z in zip(F, r)]}, ensure_ascii=False, indent=1))
            except Exception as e: (T / f'{nom}.rev').write_text(json.dumps({'id': d['id'], 'error': repr(e), 'frases': []}))
            with s.l: s.pend -= 1
    def estado(s):
        hechos = {}; mal = {}; ini = s.desde()
        for f in sorted((f for f in T.glob('*.json') if f.stat().st_mtime >= ini), key=lambda f: f.stat().st_mtime):
            i = f.name.split('-')[0]
            if i in ('prueba', 'repetir'): pass
            else: hechos[i] = hechos.get(i, 0) + 1
            v = f.with_suffix('.rev')
            if v.exists():
                for z in json.loads(v.read_text())['frases']:
                    k = (z['id'], z['f'])
                    if z['ok']: mal.pop(k, None)
                    else: mal[k] = z['oido']
        g = {x['id']: x for x in s.g()}; rep = [{'id': i, 'f': f, 'oido': o, **g[i]['frases'][f]} for (i, f), o in mal.items() if i in g and f < len(g[i]['frases'])]
        return {'hechos': hechos, 'repetir': rep, 'revisando': s.pend}
