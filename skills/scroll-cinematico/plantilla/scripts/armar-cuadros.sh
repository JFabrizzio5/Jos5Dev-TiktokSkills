#!/usr/bin/env bash
# Convierte un video en los cuadros del hero (receta de cometax.click: 190 JPG 1120×630 de ~23 KB = 4.4 MB).
#   scripts/armar-cuadros.sh <video> [cuadros=190] [ancho=1120] [calidad=7]
# calidad: -q:v de ffmpeg (2 = mejor y más pesado, 10 = más ligero). Luego ajusta `total` en js/main.js.
#
# ¿Solo tienes fotos? Arma primero el video con zoom lento y fundidos (como CometaX-Hero-Opciones/hero-a/armar.sh):
#   ffmpeg -loop 1 -framerate 24 -t 3 -i a.png -loop 1 -framerate 24 -t 3 -i b.png -filter_complex \
#     "[0:v]scale=2688:-1,zoompan=z='1+0.1*on/72':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1280x720:fps=24[a];\
#      [1:v]scale=2688:-1,zoompan=z='1+0.1*on/72':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1280x720:fps=24[b];\
#      [a][b]xfade=transition=fade:duration=0.5:offset=2.5[v]" -map "[v]" -c:v libx264 -pix_fmt yuv420p recorrido.mp4
set -euo pipefail
VIDEO=${1:?Uso: armar-cuadros.sh <video> [cuadros] [ancho] [calidad]}
N=${2:-190}; ANCHO=${3:-1120}; Q=${4:-7}
SALIDA="$(dirname "$0")/../assets/cuadros"
mkdir -p "$SALIDA"
rm -f "$SALIDA"/c*.jpg
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VIDEO")
ffmpeg -v error -y -i "$VIDEO" -vf "fps=$N/$DUR,scale=$ANCHO:-2" -q:v "$Q" -frames:v "$N" "$SALIDA/c%04d.jpg"
echo "cuadros=$(ls "$SALIDA" | wc -l | tr -d ' ') peso=$(du -sh "$SALIDA" | cut -f1) (duración del video: ${DUR}s)"
