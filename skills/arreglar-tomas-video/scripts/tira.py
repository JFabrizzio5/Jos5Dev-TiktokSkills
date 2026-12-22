"""Tira de cuadros de un video, cada uno con su segundo. Uso: tira.py video salida.jpg [desde hasta cuantos] [espejo]"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) < 3:
    sys.exit(__doc__)
v, sal = sys.argv[1:3]
r = [x for x in sys.argv[3:] if x != 'espejo']
esp = 'hflip,' if 'espejo' in sys.argv else ''
dura = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
ini, fin, n = (float(r[0]), float(r[1]), int(r[2])) if len(r) == 3 else (0, max(0, dura - .1), 20)
tmp = tempfile.mkdtemp()


def cuadro(i):
    t, p = ini + (fin - ini) * i / max(1, n - 1), f'{tmp}/{i}.png'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', v, '-frames:v', '1', '-vf', esp + 'scale=186:-2', p])
    return (t, Image.open(p).convert('RGB')) if os.path.exists(p) else None


with ThreadPoolExecutor(5) as ex:
    I = [x for x in ex.map(cuadro, range(n)) if x]
h, col = I[0][1].height, min(10, len(I))
o = Image.new('RGB', (col * 189, -(-len(I) // col) * (h + 3)))
d = ImageDraw.Draw(o)
try:
    letra = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 20)
except OSError:
    letra = ImageFont.load_default()
for k, (t, im) in enumerate(I):
    x, y = (k % col) * 189, (k // col) * (h + 3)
    o.paste(im, (x, y))
    d.rectangle((x, y, x + 56, y + 24), fill='black')
    d.text((x + 4, y + 1), f'{t:.1f}', fill='white', font=letra)
o.save(sal, quality=86)
print(sal, o.size)
