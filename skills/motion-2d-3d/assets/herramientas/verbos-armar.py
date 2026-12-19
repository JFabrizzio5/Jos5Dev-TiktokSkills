"""Motion graphics «verbos»: voz de Alberto + frases reales + ritmo hecho aquí mismo (sin música de nadie). Uso: audio/cine/.venv/bin/python herramientas/verbos-armar.py <id> …"""
import json, sys, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
R = Path(__file__).resolve().parent.parent; SR = 48000; S = R / 'audio/sfx-libreria'; sys.path.insert(0, str(R / 'anuncios/cine')); from verbos import V
import runpy; V.update({p.stem: runpy.run_path(str(p))['C'] for p in (R / 'anuncios/cine/d2').glob('*.py')})   # piezas 2D: una por archivo
VALB = 'highpass=f=70,equalizer=f=120:t=q:w=1:g=2,equalizer=f=320:t=q:w=1.2:g=-1.5,deesser=i=0.25,acompressor=threshold=-20dB:ratio=2.4:attack=8:release=130:makeup=2,loudnorm=I=-15.5:TP=-2'
VREAL = 'highpass=f=80,equalizer=f=120:t=q:w=1:g=3,equalizer=f=400:t=q:w=1.2:g=-2.5,equalizer=f=3500:t=q:w=1.2:g=2,deesser=i=0.35,acompressor=threshold=-22dB:ratio=3:attack=6:release=110:makeup=3,loudnorm=I=-15.5:TP=-2'
REAL = {'7916': 'audio/anuncios/x-persona-tmp/voz-7916.wav', '7915': 'audio/anuncios/x-doctor-tmp/voz-7915.wav', '7938': 'audio/anuncios/a-secuestro-tmp/voz-7938.wav', '7931': 'audio/anuncios/a-inmo-tmp/voz-7931.wav', **{p.stem: f'audio/cine/clips/{p.name}' for p in (R / 'audio/cine/clips').glob('*.wav')}}
def carga(p, f='anull', a=None, b=None): return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', *(['-ss', str(a), '-to', str(b)] if a is not None else []), '-i', str(p), '-af', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
def recorta(x): w = SR // 100; e = np.sqrt((x[:len(x) // w * w].reshape(-1, w) ** 2).mean(1)); on = np.where(e > .006)[0]; x = x[max(0, on[0] - 2) * w:(on[-1] + 10) * w]; n = SR // 60; x[:n] *= np.linspace(0, 1, n); x[-n * 3:] *= np.linspace(1, 0, n * 3); return x
def s(d): return np.arange(int(d * SR)) / SR
rng = np.random.default_rng(7)
kick = lambda fu=1.: (lambda t: np.sin(2 * np.pi * np.cumsum(44 + 110 * np.exp(-t * 38)) / SR) * np.exp(-t * (9 if fu < 1.2 else 4.5)) * fu)(s(.55 if fu < 1.2 else 1.3))
tac = (lambda t: (np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 130) + rng.standard_normal(len(t)) * np.exp(-t * 260) * .5) * .5)(s(.09))
hat = (lambda t: np.diff(rng.standard_normal(len(t)), prepend=0) * np.exp(-t * 85) * .22)(s(.08))
bajo = lambda f: (lambda t: np.tanh(np.sin(2 * np.pi * f * t) * 1.5 + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5.5) * np.minimum(1, t / .006) * .5)(s(.42))
nota = (lambda t: sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1318.5, 7), (1975.5, 9), (2637, 12))) * .22)(s(.7))
caida = (lambda t: np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .8], [420, 60])) / SR) * np.exp(-t * 2.2) * .35)(s(.8))
aire = lambda d, a, b: (lambda t: (lambda n: n * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6)(np.convolve(rng.standard_normal(len(t)), np.ones(int(SR / b)) / (SR / b), 'same') - np.convolve(rng.standard_normal(len(t)), np.ones(int(SR / a)) / (SR / a), 'same') * .4) * 1.6)(s(d))
clac = (lambda t: (np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 210) + np.sin(2 * np.pi * 820 * t) * np.exp(-t * 95) * .8 + rng.standard_normal(len(t)) * np.exp(-t * 420) * .5) * .5)(s(.12))
bote = (lambda t: np.sin(2 * np.pi * np.cumsum(70 + 160 * np.exp(-t * 60)) / SR) * np.exp(-t * 18) * .8)(s(.3))
acorde = (lambda t: sum(np.sin(2 * np.pi * f * t) * (.5 + .5 * np.sin(2 * np.pi * .6 * t + i)) for i, f in enumerate((110, 164.8, 220, 277.2, 329.6))) * np.minimum(1, t / .5) * np.exp(-t * .9) * .12)(s(3.2))
for ident in sys.argv[1:] or V:
    c = V[ident]; N = int(c['dur'] * SR) + 1; m = np.zeros(N); voz = np.zeros(N)
    def pon(x, t, db, dst=None): dst = m if dst is None else dst; i = max(0, int(t * SR)); x = x[:max(0, N - i)]; dst[i:i + len(x)] += x * 10 ** (db / 20)
    for k, t in c.get('voz', []): pon(recorta(carga(R / (f'audio/cine/verbos-{k:02d}.wav' if isinstance(k, int) else f'audio/cine/{k}.wav'), VALB)), t, 0, voz)
    for f, a, b, t in c.get('real', []): pon(recorta(carga(R / REAL[f], VREAL, a, b)), t, 0, voz)
    a, b = c.get('compas', (0, 0)); t = a; n = 0
    while t < b - .05:
        pon(hat, t + .25, -11); n % 2 and pon(hat, t, -14); pon(bajo([55, 55, 65.4, 49][(n // 4) % 4]), t + (.25 if n % 4 == 3 else 0), -13); n += 1; t += .5
    for t, g in c['golpes']: pon(dict(k=kick(), K=kick(1.5), t=tac, n=nota, c=caida, w=aire(.45, 300, 2600), W=aire(.9, 200, 1500), l=clac, b=bote, a=acorde)[g], t, dict(k=-5, K=-2, t=-9, n=-13, c=-9, w=-15, W=-13, l=-9, b=-7, a=-9)[g])
    e = np.convolve(np.abs(voz), np.ones(SR // 12) / (SR // 12), 'same'); duc = 1 - .55 * np.clip(e / .05, 0, 1); mez = voz + m * duc; sf.write(f'/tmp/{ident}.wav', mez / max(1, np.abs(mez).max()), SR)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'/tmp/{ident}.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ac', '2', '-ar', str(SR), str(R / f'video/cine-public/audio/{ident}.wav')], check=True)
    json.dump(dict(dur=c['dur'], fps=60, audio=f'audio/{ident}.wav', serie='verbos', tomas=[dict(t=0, dur=c['dur'], tipo='plano', modo=c.get('modo', 'verbos'), m={}, datos=c.get('escenas', []))], subs=[]), open(R / f'video/src/cine/{ident}.json', 'w'), ensure_ascii=False, indent=1); print(ident, c['dur'])
