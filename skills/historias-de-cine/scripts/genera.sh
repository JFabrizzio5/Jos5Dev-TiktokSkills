#!/usr/bin/env bash
# Toma real a partir de una imagen, con Kling 4.5. Sin SI=1 solo cotiza. Uso: [SI=1 TOPE=8 BORRADOR=1] genera.sh <imagen.png> <pedido.txt> <segundos> <salida.mp4>
set -euo pipefail
. ~/.claude/skills/higgsfield-cometax/scripts/_higgsfield.sh
corre "$4" "${MODELO:-kling_4_5_preview}" --duration "$3" --aspect_ratio 9:16 --resolution 1080p ${BORRADOR:+--draft true} --start-image "$1" --prompt "$(cat "$2")"
