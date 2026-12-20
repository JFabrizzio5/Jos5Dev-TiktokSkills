#!/usr/bin/env bash
# Vista previa de un video vertical: webp animado con orillas redondas y botón de play.
# Uso: clip.sh video.mp4 segundo_inicial salida.webp [duración=4] [ancho=420] [facebook|instagram|youtube|play]
# Escoge un tramo donde pase algo (entra un título, cambia la toma). Pesa 400–900 KB; seis por README es buen tope.
set -euo pipefail
v="$1"; ini="$2"; sal="$3"; dur="${4:-4}"; an="${5:-420}"; red="${6:-play}"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
ffmpeg -v error -ss "$ini" -t "$dur" -i "$v" -vf "fps=15,scale=$an:-2:flags=lanczos" "$t/%03d.png"
python3 - "$t" "$red" <<'P'
import glob, sys
from PIL import Image, ImageDraw
for f in sorted(glob.glob(sys.argv[1] + '/*.png')):
    im = Image.open(f).convert('RGB'); w, h = im.size
    m = Image.new('L', (w * 4, h * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), w * 4 * .073, fill=255)
    im = im.convert('RGBA')
    k = 240; b = Image.new('RGBA', (k, k)); d = ImageDraw.Draw(b); red = sys.argv[2]
    if red == 'facebook':
        d.ellipse((6, 6, k - 6, k - 6), fill='#0866ff'); d.rounded_rectangle((112, 76, 146, 234), 4, fill='white'); d.rectangle((84, 112, 172, 142), fill='white')
        d.arc((112, 52, 196, 136), 180, 275, fill='white', width=33); d.ellipse((6, 6, k - 6, k - 6), outline='#0866ff', width=6)
    elif red == 'instagram':
        g = Image.new('RGB', (k, k)); g.putdata([tuple(int(a + (c - a) * min(1, (x + k - y) / (2 * k) * 1.1)) for a, c in zip((250, 170, 50), (190, 40, 190))) for y in range(k) for x in range(k)])
        q = Image.new('L', (k, k)); ImageDraw.Draw(q).rounded_rectangle((6, 6, k - 6, k - 6), 62, fill=255); b.paste(g, (0, 0), q)
        d.rounded_rectangle((54, 54, 186, 186), 40, outline='white', width=15); d.ellipse((88, 88, 152, 152), outline='white', width=15); d.ellipse((154, 68, 172, 86), fill='white')
    else:
        d.ellipse((6, 6, k - 6, k - 6), fill='#ff0033' if red == 'youtube' else '#7c3aed'); d.polygon([(94, 70), (94, 170), (178, 120)], fill='white')
    z = round(w * .125); im.alpha_composite(b.resize((z, z), Image.LANCZOS), (w - z - round(w * .05), round(w * .05))); im.putalpha(m.resize((w, h))); im.save(f)
P
img2webp -loop 0 -lossy -q 66 -m 6 -d 67 "$t"/*.png -o "$sal" >/dev/null
du -h "$sal"
