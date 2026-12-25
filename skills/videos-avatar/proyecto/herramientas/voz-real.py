"""Mejora una voz grabada con micrófono USB cerca de la boca: reconstruye picos saturados, quita retumbe y ruido, ecualiza y empareja el volumen (~-16 LUFS).
Uso: voz-real.py <entrada.wav> <salida.wav>"""
import subprocess, sys
CAD = ','.join(['volume=-9dB', 'adeclip=window=55:overlap=75:arorder=8:threshold=10', 'highpass=f=75:poles=2', 'afftdn=nr=10:nf=-62:tn=0',
 'equalizer=f=140:t=q:w=0.9:g=2.5', 'equalizer=f=450:t=q:w=1.2:g=-3', 'equalizer=f=3600:t=q:w=0.9:g=4.5', 'highshelf=f=8000:g=5', 'deesser=i=0.4:m=0.5:f=0.5',
 'acompressor=threshold=-28dB:ratio=1.9:attack=10:release=160:knee=6:makeup=8dB', 'acompressor=threshold=-12dB:ratio=3:attack=2:release=60:knee=4:makeup=3dB', 'alimiter=limit=0.79:attack=3:release=60:level=0'])
def corre(e, s, g=0): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', e, '-af', CAD.replace('alimiter', f'volume={g}dB,alimiter'), '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s24le', s], check=True)
def lufs(p): return float([l for l in subprocess.run(['ffmpeg', '-nostdin', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('\n') if l.strip().startswith('I:')][-1].split()[1])
if __name__ == '__main__':
    g = 0
    for _ in range(3): corre(sys.argv[1], sys.argv[2], g); d = -16 - lufs(sys.argv[2]); g += d; print('ajuste', round(d, 1))
