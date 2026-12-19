#!/bin/bash
# Rehace solo el audio de piezas ya renderizadas (voz, clips o golpes nuevos) sin volver a renderizar la imagen. Uso: cambiar-audio.sh <id> [id ...]
cd "$(dirname "$0")/.." || exit 1
for i in "$@"; do V=video/out/cine/$i; audio/cine/.venv/bin/python herramientas/verbos-armar.py "$i" >/dev/null || exit 1
  for f in "$V" "$V-ligero"; do ffmpeg -nostdin -v error -y -i "$f.mp4" -i "video/cine-public/audio/$i.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a $([ "$f" = "$V" ] && echo 256k || echo 160k) -shortest -movflags +faststart "/tmp/ca-$i.mp4" && mv "/tmp/ca-$i.mp4" "$f.mp4"; done
  echo "$i $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V.mp4") s"; done
