#!/usr/bin/env bash
# render.sh <id>: video con su audio en salida/<id>.mp4 y una copia ligera para revisarlo en el celular. Uno a la vez.
set -euo pipefail; cd "$(dirname "$0")/.."; id="$1"; mkdir -p salida
npx remotion render src/index.tsx "$id" "salida/$id-mudo.mp4" --public-dir=public --gl=angle --concurrency="${HILOS:-4}" --muted --crf=16 ${CHROME:+--browser-executable="$CHROME"}
ffmpeg -nostdin -v error -y -i "salida/$id-mudo.mp4" -i "voz/$id.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "salida/$id.mp4"
ffmpeg -nostdin -v error -y -i "salida/$id.mp4" -vf scale=720:-2 -r 30 -c:v libx264 -preset veryfast -crf 24 -c:a aac -b:a 160k -movflags +faststart "salida/$id-ligero.mp4"; rm "salida/$id-mudo.mp4"; ls -lh salida
