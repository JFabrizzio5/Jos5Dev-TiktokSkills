"""Personas recortadas de una toma, cuadro por cuadro, para meter letras y objetos DETRÁS de ellas. Uso: capa-video.py <cuadros/> <mascara.gray> <carpeta de salida> [reducción]"""
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd
F = sorted(glob.glob(sys.argv[1] + '/*.png')); W, H = Image.open(F[0]).size; M = np.memmap(sys.argv[2], np.uint8, 'r', shape=(len(F), H, W)); O = sys.argv[3]; os.makedirs(O, exist_ok=True)
def uno(i):
    a = np.asarray(Image.open(F[i]).convert('RGB')).astype(np.float32); m = M[max(0, i - 1):i + 2].astype(np.float32).mean(0) * .4 + M[i].astype(np.float32) * .6; k = np.clip((nd.gaussian_filter(m, .8) - 96) / 104, 0, 1)
    dentro = nd.gaussian_filter((k > .97).astype(np.float32), 5); c = np.stack([nd.gaussian_filter(a[..., j] * (k > .97), 5) for j in range(3)], -1) / np.maximum(dentro, 1e-3)[..., None]; b = np.clip((1 - k) * 1.2, 0, 1)[..., None] * (dentro > .02)[..., None]   # en la orilla, el color de adentro: así no carga pedacitos de cielo
    Image.fromarray(np.dstack([np.clip(a * (1 - b) + c * b, 0, 255), k * 255]).astype(np.uint8)).save(f'{O}/{i:03d}.webp', quality=88, method=2)
with ThreadPoolExecutor(6) as ex: list(ex.map(uno, range(len(F))))
print(len(F), 'capas')
