#!/bin/bash
# Render rápido de las piezas 2D (d-*), 2.6× más veloz que cola.sh: Chrome sin ventana y paquete ligero (sin los 2.4 GB de clips).
# PAQ=<carpeta> usa otro paquete. Uso: render2d.sh paquete | render2d.sh d-<id> [d-<id> ...]   Las piezas con clips reales (auto, cuadra, aburrido) siguen en cola.sh.
cd "$(dirname "$0")/../video" || exit 1
HS=$(find ~/.cache/puppeteer/chrome-headless-shell -name chrome-headless-shell -type f | sort | tail -1); W=/tmp/chrome-2d.sh; printf '#!/bin/sh\nexec "%s" --run-all-compositor-stages-before-draw "$@"\n' "$HS" > $W; chmod +x $W
paquete(){ rm -rf cine-public-2d; mkdir -p cine-public-2d/audio; for k in obj logos grano cap tresd; do cp -cR cine-public/$k cine-public-2d/; done; ffmpeg -nostdin -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 1 /tmp/sil.wav; for f in cine-public/audio/d-*.wav; do cp /tmp/sil.wav "cine-public-2d/audio/$(basename "$f")"; done; rm -rf paq-2d; npx remotion bundle src/cine/index.ts --out-dir paq-2d --public-dir cine-public-2d 2>&1 | grep -i error; }
[ "$1" = paquete ] && { paquete; exit; }
while pgrep -f "^node .*remotion render" >/dev/null; do sleep 3; done
for i in "$@"; do V=out/cine/$i; A=cine-public/audio/$i.wav; mkdir -p out/cine
  npx remotion render "${PAQ:-paq-2d}" "cine-$i" "/tmp/$i-mudo.mp4" --muted --gl=angle --browser-executable=$W --concurrency=8 --jpeg-quality=95 --crf=14 --color-space=bt709 --timeout=120000 > "$V.log" 2>&1 || { echo "FALLO $i"; tail -c 500 "$V.log"; continue; }
  ffmpeg -nostdin -v error -y -i "/tmp/$i-mudo.mp4" -i "$A" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$V.mp4" && rm -f "/tmp/$i-mudo.mp4"
  ffmpeg -nostdin -v error -y -i "$V.mp4" -vf scale=720:-2:flags=lanczos -c:v libx264 -crf 20 -preset medium -movflags +faststart -c:a aac -b:a 160k "$V-ligero.mp4"
  ffmpeg -nostdin -v error -y -i "$V-ligero.mp4" -vf "fps=0.6,scale=-2:300,tile=10x3" -frames:v 1 "/tmp/hoja-$i.jpg"
  echo "LISTO $i $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V-ligero.mp4") s $(ffmpeg -nostdin -hide_banner -i "$V-ligero.mp4" -af ebur128 -f null - 2>&1 | grep ' I:' | tail -1)"; done
