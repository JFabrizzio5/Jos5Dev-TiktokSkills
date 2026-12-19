#!/bin/bash
# Pieza 2D-3D de una sola toma, de la voz al video final. Uso: toma3d.sh [-n pasadas] <id> [<id> …]
# Requiere: voz en audio/cine/<id>-NN.wav, tiempos.py <id>, video/tresd/<id>.js en pagina.js, D2<Nombre>.tsx registrado y anuncios/cine/d2/d-<id>.py
cd "$(dirname "$0")/.." || exit 1; N=64; [ "$1" = -n ] && { N=$2; shift 2; }
for i in "$@"; do audio/cine/.venv/bin/python herramientas/verbos-armar.py "d-$i"; while pgrep -f "^node tresd/render.mjs" >/dev/null; do sleep 3; done   # con ^node: si no, espera a cualquier shell que mencione el script
  (cd video; node tresd/render.mjs "$i" "cine-public/tresd/$i.mp4" --n "$N" </dev/null | grep -E "FIN|ERROR"); done
