# Arma C a partir de tiempos.json (herramientas/tiempos.py): voz, duración y golpes por palabra.
import json, re, unicodedata, pathlib
J = json.loads((pathlib.Path(__file__).resolve().parents[2] / 'video/src/cine/tiempos.json').read_text()); n = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
class Voz:
    def __init__(v, k): v.k = k; v.__dict__.update(J[k])
    def p(v, i, w, vez=1): return [v.V[i] + s for a, s in v.P[i] if a.startswith(n(w))][vez - 1]
    def C(v, golpes): return dict(modo='d2' + v.k, dur=v.dur, voz=[(f'{v.k}-{i + 1:02d}', t) for i, t in enumerate(v.V)], golpes=sorted((round(max(0, t), 2), g) for t, g in [*golpes, (v.fin - .4, 'W'), (v.fin + .05, 'K'), (v.fin + .34, 'a')]))
