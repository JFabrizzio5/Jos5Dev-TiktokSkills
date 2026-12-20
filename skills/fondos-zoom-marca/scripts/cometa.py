"""Versión animada: un cometa cruza el cielo de un fondo ya hecho. MP4 de 12 s sin sonido, menos de 2 MB, para Zoom.

Uso: cometa.py fondo.jpg salida.mp4
El cielo tiene que estar limpio (sin un cometa fijo) y la marca arriba: el cometa pasa por detrás de las letras.
"""
import subprocess
import sys
import numpy as np
from PIL import Image

W, H, FPS, DUR, ENTRA, SALE, ALTO = 1920, 1080, 30, 12, 2, 9, 700
base = np.asarray(Image.open(sys.argv[1]).convert('RGB').resize((W, H)))
cielo = base[:ALTO].astype('float32') / 255
libre = cielo.max(-1, keepdims=True) < .6                                     # no pinta encima de letras ni luces
Y, X = np.mgrid[0:ALTO, 0:W].astype('float32')
baja = np.clip((ALTO - 10 - Y) / 80, 0, 1)[..., None]                         # se apaga antes de la franja de abajo
f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
g = np.arctan2(.2, 1)
for i in range(FPS * DUR):
    t, q = i / FPS, base.copy()
    if ENTRA < t < SALE:
        u = (t - ENTRA) / (SALE - ENTRA) * 3200
        dx, dy = X - (u - 200), Y - (130 + u * .2)
        a, b = dx * np.cos(g) + dy * np.sin(g), dy * np.cos(g) - dx * np.sin(g)
        cola = np.where(a < 0, np.exp(np.minimum(a, 0) / 230), 0) * np.exp(-(b / (1.1 + np.clip(-a, 0, 900) / 420)) ** 2)
        halo = np.exp(-(a ** 2 + b ** 2) / 450) * .4 + np.exp(-(a ** 2 + b ** 2) / 18)
        luz = (cola[..., None] * np.array([.85, .8, 1]) + halo[..., None] * np.array([.86, .78, 1])) * baja * libre
        q[:ALTO] = (np.clip(cielo + luz, 0, 1) * 255).astype('uint8')
    f.stdin.write(q.tobytes())
f.stdin.close()
if f.wait():
    raise SystemExit('ffmpeg falló')
print(sys.argv[2])
