"""Uso: ESCENAS=carpeta SALIDA=public/h prepara.py [nombre…]     (los recortes de persona, en ESCENAS/rec/<nombre>.png)
Pasa las escenas de ChatGPT a tamaño de video: h/<n>.jpg (completa) y h/<n>-s.png (ellos recortados). Los celulares en verde salen con la pantalla hueca (h/<n>.png) y sus cuatro esquinas en h/pantallas.json."""
import glob, json, os, sys
import numpy as np
from PIL import Image, ImageFilter
E = os.environ.get('ESCENAS', 'escenas') + '/'; O = os.environ.get('SALIDA', 'public/h') + '/'; W, H = 1080, 1920; os.makedirs(O, exist_ok=True)
def cubre(im): k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x, y = (im.width - W) // 2, (im.height - H) // 2; return im.crop((x, y, x + W, y + H))
def recta(p, eje):                                                                  # recta por las orillas, sin las esquinas redondas
    q = p[(p[:, 1 - eje] > np.percentile(p[:, 1 - eje], 14)) & (p[:, 1 - eje] < np.percentile(p[:, 1 - eje], 86))]; w = np.ones(len(q))
    for _ in range(8): c = np.polyfit(q[:, 1 - eje], q[:, eje], 1, w=w); r = np.abs(np.polyval(c, q[:, 1 - eje]) - q[:, eje]); w = 1 / (1 + (r / 1.2) ** 2)
    return c
P = json.load(open(O + 'pantallas.json')) if os.path.exists(O + 'pantallas.json') else {}
for f in [E + x + '.png' for x in sys.argv[1:]] or sorted(glob.glob(E + '*.png')):
    n = os.path.basename(f)[:-4]; im = cubre(Image.open(f).convert('RGB')); im = im.filter(ImageFilter.UnsharpMask(1.6, 45, 2)); im.save(O + n + '.jpg', quality=93, subsampling=0); s = E + 'rec/' + n + '.png'
    if os.path.exists(s): cubre(Image.open(s).convert('RGBA')).save(O + n + '-s.png')
    if 'verde' in n:
        a = np.asarray(im).astype(float); g = a[..., 1] - np.maximum(a[..., 0], a[..., 2]); m = g > 90; ys, xs = np.nonzero(m); filas = np.arange(ys.min(), ys.max() + 1); cols = np.arange(xs.min(), xs.max() + 1)
        iz = np.array([[xs[ys == y].min(), y] for y in filas if (ys == y).sum() > 30], float); de = np.array([[xs[ys == y].max(), y] for y in filas if (ys == y).sum() > 30], float); ar = np.array([[x, ys[xs == x].min()] for x in cols if (xs == x).sum() > 30], float); ab = np.array([[x, ys[xs == x].max()] for x in cols if (xs == x).sum() > 30], float)
        L, D = recta(iz, 0), recta(de, 0); T, B = recta(ar, 1), recta(ab, 1); cruz = lambda v, h: (lambda y: [round(float(np.polyval(v, y)), 1), round(float(y), 1)])((h[0] * v[1] + h[1]) / (1 - h[0] * v[0])); P[n] = [cruz(L, T), cruz(D, T), cruz(D, B), cruz(L, B)]
        k = np.clip((g - 6) / 34, 0, 1); q = np.asarray(Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7))) / 255.; alfa = 1 - np.clip(q * 1.15, 0, 1); c = a.copy(); cerca = np.asarray(Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(15))) > 40; tope = np.minimum(c[..., 0], c[..., 2]) + 2; c[..., 1] = np.where(cerca, np.minimum(c[..., 1], tope), np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2]) + 6)); mesa = np.clip((np.arange(H)[:, None] - 1480) / 90, 0, 1); c[..., 1] = c[..., 1] * (1 - mesa) + np.minimum(c[..., 1], (c[..., 0] + c[..., 2]) / 2 + 2) * mesa; Image.fromarray(np.dstack([np.clip(c, 0, 255), alfa * 255]).astype(np.uint8)).save(O + n + '.png'); Image.fromarray(np.clip(c * (alfa ** 1.5)[..., None], 0, 255).astype(np.uint8)).save(O + n + '.jpg', quality=93, subsampling=0);          # la de abajo también sin verde: se asomaba por la orilla
        print(n, P[n])
json.dump(P, open(O + 'pantallas.json', 'w'))
