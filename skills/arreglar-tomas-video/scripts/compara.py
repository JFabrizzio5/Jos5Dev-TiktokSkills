"""Original arriba, resultado abajo, en los mismos momentos y con zoom. Es la revisión que se hace antes de enseñar una toma con IA.

Uso: compara.py original.mp4 resultado.mp4 salida.jpg --zona x0,y0,x1,y1 [--en 0.5,1.2,3 | --seguidos desde:cuantos] [--corrido 0] [--ancho 376]
  --zona      recorte en pixeles del video (1080×1920); sin ella, el cuadro completo
  --en        segundos sueltos          --seguidos   cuadros uno tras otro (1.6:20), para cazar parpadeos
  --corrido   segundos que el original va adelantado respecto del resultado
Con --solo no pone el original: sirve para ver cuadros seguidos del resultado.
"""
import argparse, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for x in ('original', 'resultado', 'salida'):
    a.add_argument(x)
a.add_argument('--zona')
a.add_argument('--en')
a.add_argument('--seguidos')
a.add_argument('--corrido', type=float, default=0)
a.add_argument('--ancho', type=int, default=376)
a.add_argument('--solo', action='store_true')
a = a.parse_args()


def dato(v, campo):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', campo, '-of', 'csv=p=0', v], capture_output=True, text=True)
    return r.stdout.strip().split('\n')[0].strip(',')


def numero(x):
    n, _, d = x.partition('/')
    return float(n) / float(d or 1)


dura, fps = float(dato(a.resultado, 'format=duration')), numero(dato(a.resultado, 'stream=r_frame_rate'))
if a.seguidos:
    t0, n = a.seguidos.split(':')
    T = [float(t0) + i / fps for i in range(int(n))]
elif a.en:
    T = [float(x) for x in a.en.split(',')]
else:
    T = [dura * (i + .5) / 10 for i in range(10)]
zona = tuple(int(float(x)) for x in a.zona.split(',')) if a.zona else None
tmp = tempfile.mkdtemp()


def cuadro(v, t, n):
    p = os.path.join(tmp, n + '.png')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{max(0, t):.4f}', '-i', v, '-frames:v', '1', '-vf', 'scale=1080:-2', p])
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert('RGB')
    im = im.crop(zona) if zona else im
    return im.resize((a.ancho, round(a.ancho * im.height / im.width)), Image.LANCZOS)


filas = [(a.resultado, 0)] if a.solo else [(a.original, a.corrido), (a.resultado, 0)]
with ThreadPoolExecutor(6) as ex:
    R = [list(ex.map(lambda z: cuadro(v, z[1] + d, f'{k}-{z[0]}'), enumerate(T))) for k, (v, d) in enumerate(filas)]
h = next(im.height for f in R for im in f if im)
col = min(len(T), max(1, 1890 // (a.ancho + 2)))
ren = -(-len(T) // col)
hoja = Image.new('RGB', (col * (a.ancho + 2), ren * len(filas) * (h + 2)))
d = ImageDraw.Draw(hoja)
try:
    letra = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 18)
except OSError:
    letra = ImageFont.load_default()
for i, t in enumerate(T):
    for k, f in enumerate(R):
        x, y = (i % col) * (a.ancho + 2), ((i // col) * len(filas) + k) * (h + 2)
        if f[i]:
            hoja.paste(f[i], (x, y))
        d.text((x + 4, y + 2), f'{t:.2f}' + ('' if k or a.solo else ' original'), fill=(255, 60, 60), font=letra)
hoja.save(a.salida, quality=92)
print(a.salida, hoja.size, f'{len(T)} momentos')
