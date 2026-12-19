"""Da de alta una pieza 2D. Uso: registrar.py Componente:Archivo:id  (p. ej. Dilo:D2Dilo:dilo)"""
import sys; from pathlib import Path
S = Path(__file__).resolve().parent.parent / 'video/src/cine'; P, R = S / 'Plano2D.tsx', S / 'Root.tsx'; t, r = P.read_text(), R.read_text()
for a in sys.argv[1:]:
    c, f, i = a.split(':')
    if f"./{f}'" not in t: t = t.replace("import {Pasos} from './D2Pasos';", f"import {{Pasos}} from './D2Pasos';\nimport {{{c}}} from './{f}';", 1).replace('d2dueno: Dueno,', f'd2dueno: Dueno, d2{i}: {c},', 1)
    if f'./d-{i}.json' not in r: r = r.replace("import d_dueno from './d-dueno.json';", f"import d_dueno from './d-dueno.json';\nimport d_{i} from './d-{i}.json';", 1).replace('const VIDEOS = {', f"const VIDEOS = {{'d-{i}': d_{i}, ", 1)
P.write_text(t); R.write_text(r)
