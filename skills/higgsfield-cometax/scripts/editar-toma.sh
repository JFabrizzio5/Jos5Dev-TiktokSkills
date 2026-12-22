#!/usr/bin/env bash
# Edita una toma real con Kling 3.0 Omni Edit (conserva cara, tiempos y cámara). Por omisión SOLO COTIZA.
# Uso:  editar-toma.sh salida.mp4 toma.mp4 pedido.txt referencia1.jpg [referencia2.jpg …]
#       SI=1 editar-toma.sh …     genera y descarga: gasta créditos
#       TOPE=60                   no genera si la cotización pasa de ese número      MODO=std|pro|4k (pro)
set -euo pipefail
[ $# -ge 3 ] || { sed -n '2,5p' "$0" >&2; exit 1; }
. "$(dirname "$0")/_higgsfield.sh"
sal="$1"; toma="$2"; pedido="$3"; shift 3
for x in "$toma" "$pedido" "$@"; do [ -f "$x" ] || { echo "No existe $x" >&2; exit 1; }; done
refs=(); for x in "$@"; do refs+=(--image "$x"); done
corre "$sal" kling_video_edit --video "$toma" ${refs[@]+"${refs[@]}"} --prompt "$(cat "$pedido")" --mode "${MODO:-pro}"
