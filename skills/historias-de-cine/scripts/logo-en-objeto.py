"""EJEMPLO hecho para un cohete blanco que sube: cambia los colores que lo ubican (ventana azul, caja roja), la distancia al logo y el radio.
Pinta el símbolo real de CometaX en el fuselaje del cohete de Kling, siguiéndolo cuadro por cuadro. Necesita simbolo.png con transparencia. Uso: logo-en-objeto.py <carpeta con los cuadros .png> <salida.mp4>"""
import glob, subprocess, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
F = sorted(glob.glob(sys.argv[1] + '/*.png')); A = [np.asarray(Image.open(f).convert('RGB')).astype(np.float32) for f in F]; H, W = A[0].shape[:2]
def mancha(m, minimo):                                                              # la mancha de ese color que está más arriba (hay dos cajas rojas: la buena es la del fuselaje)
    L, n = nd.label(m); S = nd.sum(m, L, range(1, n + 1)) if n else []; C = [nd.center_of_mass(L == j + 1) for j in range(n) if S[j] > minimo]; return min(C) if C else None
P = []
for a in A:                                                                         # la ventana azul, y cuando ya salió, la caja roja (van 402 px separadas)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = (b - r > 45) & (g - r > 25) & (b > 120); m[:, :400] = 0; m[:, 720:] = 0; v = mancha(m, 4300)
    m = nd.binary_opening((r - g > 85) & (r - b > 70) & (r > 110), iterations=3); m[:, :690] = 0; m[:, 760:] = 0; q = mancha(m, 1200); ant = next((p for p in P[::-1] if p), None); P.append((v[1] + 5, v[0] + 402) if v and v[0] > 60 else (q[1] - 182, q[0]) if q and P and P[-1] and ant[1] - 60 < q[0] < ant[1] and q[0] > 45 else None)   # si se pierde ya no se vuelve a buscar: la de abajo no es
ok = [i for i, p in enumerate(P) if p]; X = np.interp(range(len(P)), ok, [P[i][0] for i in ok]); y = np.array([P[i][1] for i in ok])
fin = ok[-1]; vel = (y[-1] - y[-4]) / (ok[-1] - ok[-4]); Y = np.array([np.interp(i, ok, y) if i <= fin else y[-1] + vel * (i - fin) for i in range(len(P))]); X = nd.gaussian_filter1d(X, 2); Y = nd.gaussian_filter1d(Y, .6)
s = Image.open('simbolo.png').convert('RGBA'); AN, AL = 176, round(176 * 892 / 1128); k = 4; L = np.asarray(s.resize((AN * k, AL * k), Image.LANCZOS))[..., 3].astype(np.float32) / 255; Rr = 158 * k   # 158: radio del fuselaje
u = np.arange(-AN * k // 2, AN * k // 2); th = np.arcsin(np.clip(u / Rr, -1, 1)) * Rr; L = np.stack([np.interp(th, u, fila, 0, 0) for fila in L])                 # envuelto en el cilindro
L = np.pad(L, 40 * k); TIN = np.array([.27, .12, .62], np.float32)                      # el morado de la punta, contra el blanco del fuselaje: así hereda la luz del fuego
p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-g', '1', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', sys.argv[2]], stdin=subprocess.PIPE)
for i, a in enumerate(A):
    v = abs(Y[min(i + 1, len(Y) - 1)] - Y[max(i - 1, 0)]) / 2; m = nd.gaussian_filter(L, .9 * k); m = nd.uniform_filter1d(m, max(1, int(v * .42 * k)), axis=0); h, w = m.shape; x0, y0 = X[i] - w / k / 2, Y[i] - h / k / 2
    ix, iy = int(np.floor(x0)), int(np.floor(y0)); q = nd.shift(m, ((y0 - iy) * k, (x0 - ix) * k), order=1)[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k).mean((1, 3))
    y1, y2 = max(0, iy), min(H, iy + q.shape[0]); o = a.copy()
    if y2 > y1: z = o[y1:y2, ix:ix + q.shape[1]]; c = q[y1 - iy:y2 - iy, :, None] * .94; o[y1:y2, ix:ix + q.shape[1]] = z * (1 - c + c * TIN)
    p.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('listo', len(A), 'cuadros')
