"""Cambia el fondo de una toma a cámara por lugares que siguen la historia, sin que parpadee.
Uso: python fondo-lugares.py toma.mp4 lugares.json salida.mp4 [micro.png]
  lugares.json  [[0, "entrevista.png"], [4.04, "taqueria.png", {"escala": 1.36, "dx": 178, "tinte": [0.90, 0.97, 1.05]}], …]   (segundo en que entra; tinte en azul, verde, rojo)
  micro.png     opcional: máscara blanca del micrófono si no se mueve (así el recorte no lo quita y lo pone)
Necesita ffmpeg, numpy, opencv-python y ./mascara-persona (swiftc -O mascara-persona.swift; macOS)."""
import json, subprocess, sys
from pathlib import Path
import cv2, numpy as np
ent, lj, sal = sys.argv[1:4]; AQ = Path(__file__).resolve().parent; L = json.loads(Path(lj).read_text()); base = Path(lj).resolve().parent
q = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', ent], capture_output=True, text=True, check=True).stdout)['streams'][0]; W, H = q['width'], q['height']; a, b = map(int, q['r_frame_rate'].split('/')); FPS = a / b
MIC = cv2.resize(cv2.imread(sys.argv[4], 0), (W, H)).astype(np.float32) / 255 if len(sys.argv) > 4 else np.zeros((H, W), np.float32)
def carga(q):
    o = q[2] if len(q) > 2 else {}; im = cv2.imread(str(base / q[1])).astype(np.float32); k = max(W / im.shape[1], H / im.shape[0]) * o.get('escala', 1.14); return cv2.GaussianBlur(cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), (0, 0), o.get('desenfoque', 5)), o
IM = [carga(q) for q in L]
def mediana(g): a, b, c, d, e = g; m, M = cv2.min, cv2.max; f = M(m(a, b), m(c, d)); h = m(M(a, b), M(c, d)); return M(m(f, h), m(M(f, h), e))   # borra lo que aparece en un solo cuadro
def pinta(j, x, masc):
    t = j / FPS; i = max(k for k, q in enumerate(L) if t >= q[0] or k == 0); g, o = IM[i]; z = 1 + .010 * min(9., t - L[i][0]); h, w = g.shape[:2]
    G = cv2.warpAffine(g, np.float32([[z, 0, W / 2 - z * w / 2 + o.get('dx', 0)], [0, z, H / 2 - z * h / 2 + o.get('dy', 0)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    f = np.frombuffer(x, 'u1').reshape(H, W, 4)[..., :3].astype(np.float32) * np.array(o.get('tinte', [1, 1, 1]), np.float32); m = np.maximum(np.clip((cv2.GaussianBlur(masc.astype(np.float32) / 255, (0, 0), 2.6) - .2) / .66, 0, 1), MIC)
    ch = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA); som = cv2.resize(cv2.GaussianBlur(ch, (0, 0), 16), (W, H)); G = G * (1 - .34 * np.roll(som, 26, axis=0)[..., None]); m = m[..., None]; return np.clip(f * m + G * (1 - m), 0, 255).astype('u1').tobytes()
dec = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', ent, '-pix_fmt', 'bgra', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE); vis = subprocess.Popen([str(AQ / 'mascara-persona'), str(W), str(H)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
enc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', ent, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy', '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
C, j, fin = [], 0, False                       # C: [cuadro, imagen, máscara]; se pinta el que ya tiene dos adelante
while True:
    while not fin and (not C or C[-1][0] < j + 2):
        x = dec.stdout.read(W * H * 4)
        if len(x) < W * H * 4: fin = True; break
        vis.stdin.write(x); vis.stdin.flush(); C.append([C[-1][0] + 1 if C else 0, x, np.frombuffer(vis.stdout.read(W * H), 'u1').reshape(H, W)])
    if not C or C[-1][0] < j: break
    D = {c[0]: c for c in C}; u, p = C[-1][0], C[0][0]; enc.stdin.write(pinta(j, D[j][1], mediana([D[min(u, max(p, j + v))][2] for v in (-2, -1, 0, 1, 2)]))); j += 1; C = [c for c in C if c[0] >= j - 2]
enc.stdin.close(); vis.stdin.close(); enc.wait(); print(j, 'cuadros →', sal)
