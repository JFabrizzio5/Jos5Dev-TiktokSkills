#!/usr/bin/env bash
# Arma el README como lo hace GitHub (su propio convertidor de Markdown) en claro y oscuro, sin subir nada.
# Uso: vista.sh carpeta_del_repo   → vista-claro.html y vista-oscuro.html (quedan fuera de git)
set -euo pipefail
cd "$1"
python3 -c "import json;print(json.dumps({'text':open('README.md',encoding='utf-8').read(),'mode':'markdown'}))" | gh api markdown --input - > .vista.tmp
trap 'rm -f .vista.tmp' EXIT
python3 - <<'P'
cuerpo = open('.vista.tmp', encoding='utf-8').read()
for n, f, t, l in (('claro', '#fff', '#1f2328', '#0969da'), ('oscuro', '#0d1117', '#f0f6fc', '#4493f8')):
    css = (f'body{{margin:0;background:{f};color:{t};font:16px/1.5 -apple-system,sans-serif}}main{{max-width:846px;margin:24px auto;padding:0 24px}}'
           f'a{{color:{l};text-decoration:none}}h2{{border-bottom:1px solid #8884;padding-bottom:.3em}}table{{border-collapse:collapse}}td,th{{border:1px solid #8884;padding:6px 13px}}img{{max-width:100%}}')
    open(f'vista-{n}.html', 'w', encoding='utf-8').write(f'<meta charset=utf-8><meta name=viewport content="width=device-width"><style>{css}</style><main>{cuerpo}</main>')
P
ex="$(git rev-parse --git-path info/exclude)"; grep -qx 'vista-\*.html' "$ex" 2>/dev/null || echo 'vista-*.html' >> "$ex"
echo "Listo: $PWD/vista-claro.html y vista-oscuro.html"
