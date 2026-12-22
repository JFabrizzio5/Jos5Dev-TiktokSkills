#!/usr/bin/env bash
# Anima una imagen con Kling 3.0. Con imagen final, el recorrido queda amarrado y no inventa el lugar. Por omisión SOLO COTIZA.
# Uso:  animar-imagen.sh salida.mp4 inicio.jpg pedido.txt segundos [final.jpg]
#       SI=1 animar-imagen.sh …   genera y descarga: gasta créditos
#       TOPE=60                   no genera si la cotización pasa de ese número      MODO=std|pro|4k (pro)   ASPECTO=9:16|16:9|1:1
set -euo pipefail
[ $# -ge 4 ] || { sed -n '2,5p' "$0" >&2; exit 1; }
. "$(dirname "$0")/_higgsfield.sh"
sal="$1"; ini="$2"; pedido="$3"; seg="$4"; fin="${5:-}"
for x in "$ini" "$pedido" ${fin:+"$fin"}; do [ -f "$x" ] || { echo "No existe $x" >&2; exit 1; }; done
corre "$sal" kling3_0 --start-image "$ini" ${fin:+--end-image "$fin"} --prompt "$(cat "$pedido")" --duration "$seg" \
  --mode "${MODO:-pro}" --aspect_ratio "${ASPECTO:-9:16}" --sound off
