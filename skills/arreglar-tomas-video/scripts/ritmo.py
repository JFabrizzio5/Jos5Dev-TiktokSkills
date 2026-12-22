"""Le da ritmo a un clip con velocidad por tramos y rampa suave. No recorta la acción: la aprieta.

Uso: ritmo.py entrada.mp4 salida.mp4 0:1.2,2.3:1.35,4.7:1.35 [cuadros=30]     (segundo de la entrada: velocidad)
Con 0:1 y 60 cuadros solo lo pasa a 60 fluidos. Conserva siempre la versión completa aparte.
Arriba de 1.6× los movimientos de manos se ven acelerados.
"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np

if len(sys.argv) < 4:
    sys.exit(__doc__)
ent, sal, tramos = sys.argv[1:4]
fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30
K = [tuple(map(float, x.split(':'))) for x in tramos.split(',')]


def dato(campo):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', campo, '-of', 'csv=p=0', ent], capture_output=True, text=True)
    return r.stdout.strip().split('\n')[0].strip(',')


n0, _, d0 = dato('stream=r_frame_rate').partition('/')
F = round(float(n0) / float(d0 or 1))                                                    # 29.97 → 30: así cada segundo cae en un cuadro exacto
dura = float(dato('format=duration'))
T = np.linspace(0, dura, 4001)
vel = np.interp(T, [k[0] for k in K], [k[1] for k in K])
nuevo = np.concatenate([[0], np.cumsum(np.diff(T) / ((vel[1:] + vel[:-1]) / 2))])        # segundo original → segundo nuevo
n = int(nuevo[-1] * fps)
tmp = tempfile.mkdtemp()
COL, INTER = 6, 'minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'


def tramo(s):
    """Interpola el segundo s a 60 cuadros, con COL cuadros de colchón a cada lado para que la unión no salte."""
    ini = max(0, s * F - COL)
    ver = f"fps={F},select='between(n,{ini},{(s + 1) * F + COL})',setpts=N/{F}/TB,{INTER},select='gte(t,{(s * F - ini) / F:.6f}-0.001)*lt(t,{((s + 1) * F - ini) / F:.6f}-0.001)',setpts=N/60/TB"
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', ent, '-vf', ver, '-fps_mode', 'passthrough', '-q:v', '1', '-start_number', str(s * 60 + 1), tmp + '/a/%05d.jpg'], check=True)


try:
    os.makedirs(tmp + '/a')
    os.makedirs(tmp + '/b')
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(tramo, range(int(np.ceil(dura - .02)))))
    hay = sorted(os.listdir(tmp + '/a'))
    N = int(hay[-1][:5])
    for i, t in enumerate(np.interp(np.arange(n) / fps, nuevo, T)):
        os.link(f'{tmp}/a/{min(N, max(1, int(round(t * 60)) + 1)):05d}.jpg', f'{tmp}/b/{i + 1:05d}.jpg')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', str(fps), '-i', tmp + '/b/%05d.jpg', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', sal], check=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(sal, f'{dura:.2f} s → {n / fps:.2f} s a {fps} cuadros')
