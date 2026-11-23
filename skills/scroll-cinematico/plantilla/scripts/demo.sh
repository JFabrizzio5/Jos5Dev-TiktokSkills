#!/usr/bin/env bash
# Material de relleno para que la plantilla corra sin nada tuyo: cuadros del hero (zoom a un fractal),
# 4 fotos del viaje con el portal marcado, capturas largas de "webs" y un video de fondo.
# Todo sale de filtros de ffmpeg (no necesita drawtext ni internet). Cámbialo por lo real cuando lo tengas:
#   scripts/armar-cuadros.sh <video> para el hero, y tus fotos y capturas en assets/.
set -euo pipefail
cd "$(dirname "$0")/.."
A=assets
mkdir -p $A/cuadros $A/viaje $A/capturas
ff() { ffmpeg -v error -y "$@"; }

# Hero: 120 cuadros 1120×630 (~20 KB c/u) de un acercamiento continuo
ff -f lavfi -i "mandelbrot=s=1120x630:rate=24:maxiter=256:start_scale=3:end_scale=0.25:end_pts=5" -frames:v 120 -q:v 7 $A/cuadros/c%04d.jpg

# Viaje: 4 fotos 1920×1080; el recuadro claro marca dónde está el portal de cada una (mismas coordenadas que main.js)
foto() { # $1 salida  $2 semilla  $3 color  $4 filtro del portal
  ff -f lavfi -i "gradients=s=1920x1080:seed=$2:n=4:type=radial,format=yuv420p" -frames:v 1 \
     -vf "drawgrid=w=120:h=120:t=1:c=white@0.08,drawbox=x=0:y=0:w=iw:h=ih:c=$3@0.18:t=fill${4:+,$4}" -q:v 4 "$1"
}
foto $A/viaje/v1.jpg 11 violet "drawbox=x=1056:y=345:w=269:h=130:c=white@0.9:t=6"
foto $A/viaje/v2.jpg 22 cyan   "drawbox=x=557:y=479:w=230:h=230:c=white@0.9:t=6"
foto $A/viaje/v3.jpg 33 orange "drawbox=x=806:y=432:w=307:h=108:c=white@0.9:t=6"
foto $A/viaje/v4.jpg 44 gold   ""

# Capturas largas: bandas que simulan secciones de una web (PC 1040 de ancho, celular 278)
captura() { # $1 salida  $2 ancho  $3 alto  $4 semilla
  ff -f lavfi -i "gradients=s=${2}x${3}:seed=$4:n=3:type=linear,format=yuv420p" -frames:v 1 \
     -vf "drawbox=x=0:y=0:w=iw:h=90:c=black@0.7:t=fill,drawgrid=w=iw:h=420:t=24:c=black@0.55,drawbox=x=iw*0.08:y=150:w=iw*0.5:h=70:c=white@0.85:t=fill" -q:v 5 "$1"
}
captura $A/capturas/pc-a.jpg 1040 3200 5
captura $A/capturas/pc-b.jpg 1040 3200 6
captura $A/capturas/movil-a.jpg 278 1700 7
captura $A/capturas/movil-b.jpg 278 1700 8

# Video de fondo del cierre (5 s en bucle) y su póster
ff -f lavfi -i "life=s=640x360:mold=10:r=24:ratio=0.1:death_color=#120a24:life_color=#7c3aed" -t 5 -c:v libx264 -pix_fmt yuv420p -crf 30 $A/fondo.mp4
ff -i $A/fondo.mp4 -frames:v 1 -q:v 5 $A/fondo.jpg

echo "listo: $(ls $A/cuadros | wc -l | tr -d ' ') cuadros, $(du -sh $A | cut -f1) en assets/"
