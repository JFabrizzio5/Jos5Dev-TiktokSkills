#!/bin/bash
# Monta, revisa y sube una pieza de toma continua. Uso: terminar3d.sh <id> <nombre-de-archivo>
cd "$(dirname "$0")/.." || exit 1; i=$1; V=video/out/cine/d-$i-ligero.mp4; herramientas/render2d.sh paquete; [ -f video/paq-2d/index.html ] || { echo "FALLO: no se armó el paquete"; exit 1; }
rm -f "$V"; herramientas/render2d.sh "d-$i"; [ -s "$V" ] || { echo "FALLO: no salió $V"; exit 1; }
ffmpeg -nostdin -v error -y -i $V -ar 16000 -ac 1 /tmp/t3.wav; whisper-cli -m ~/.cache/whisper-cpp/ggml-large-v3-turbo.bin -l es -np -nt /tmp/t3.wav 2>/dev/null | tr '\n' ' '; echo
/private/tmp/claude-501/s/372933785880/scratchpad/cvenv/bin/python - "$V" <<'P'
import cv2, numpy as np, sys
c = cv2.VideoCapture(sys.argv[1]); a = None; d = []
while 1:
    ok, f = c.read()
    if not ok: break
    f = cv2.resize(f, (180, 320)).astype(np.float32); d.append(0 if a is None else np.abs(f - a).mean()); a = f
print(len(d), 'cuadros; parpadeos:', [round(i / 60, 2) for i in range(3, len(d) - 3) if d[i] > 9 and d[i] > 2.5 * max(d[i - 1], d[i + 1], .5)])
P
cp $V "anuncios/vista/cometax-$2.mp4"; ffmpeg -nostdin -v error -y -i video/cine-public/tresd/$i.mp4 -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -movflags +faststart anuncios/vista/tomas-3d/$i.mp4; anuncios/subir-borradores.sh "d-$i" | tail -1
