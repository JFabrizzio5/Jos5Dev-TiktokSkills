"""Sincroniza una pieza con su voz sin medir a mano: recorta silencios largos, encadena las frases y saca el segundo de cada palabra.
Uso: tiempos.py <id> [<id> ...] → video/src/cine/tiempos.json; en el TSX: const t = voz('id'); t.p(2, 'llaves')"""
import sys, json, re, subprocess, os, unicodedata, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; J = R / 'video/src/cine/tiempos.json'; T = json.loads(J.read_text()) if J.exists() else {}; sys.path.insert(0, str(R / 'anuncios/cine')); from guia import G
n = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()); run = lambda *a: subprocess.run(a, capture_output=True, text=True)
PAUSA = {'publico': [.9, 1.0, 1.2, 1.1, 1.1, 1.1, 1.0], 'whats': [1.3, 1.5, 1.9, 1.5, 1.5], 'rag': [.8, .9, 1.0, 1.0, 1.3, 1.0, 1.0], 'credito3d': [.8, 1.0, 1.2, 1.1, 1.1, 1.1, 1.0], 'sellos': [.7, .9, 1.2, 1.1, 1.1, 1.1, 1.0], 'hoja': [.7, .8, .8, 1.5, 1.2, 1.3, 1.0], 'iceberg': [.8, 1.0, 1.2, 1.1, 1.2, 1.3, 1.1], 'duenos': [.7, .8, 1.3, .9, 1.2, .8, 1.0], 'reloj': [.5, 1.0, 1.1, .9, .9, 1.2, .9], 'mesa3d': [.7, .8, .8, 1.2, 1.4, 1.4, .9], 'servilleta': [.6, .9, 1.0, 1.5, 1.2, 1.4, .9], 'llaves': [.7, .8, 1.0, 1.6, 1.4, 1.2, .9], 'despegue': [.5, .5, 2.1, 1.5, 1.2, .25, 1.6, 1.1], 'preguntas': [.6, 1.9, 1.9, 1.5, 1.9, 1.9, .7], 'aliados': [.6, .7, .6, .7, 1.0, 1.1, .8], 'iaequipo': [.6, .6, .9, 1.0, 1.0, 1.2, .5], 'mvp': [.5, .6, .8, .7, 1.0, .6, .5], 'laptop': [.6, .6, .7, .7, .7, 1.2, .5]}   # aire después de cada frase: lo que se lee necesita tiempo
for k in sys.argv[1:]:
    V, D, P, t = [], [], [], .35
    for i, l in enumerate(G[k], 1):
        f = R / f'audio/cine/{k}-{i:02d}.wav'; (k, i) in {('despegue', 6)} or run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(f), '-af', 'silenceremove=start_periods=1:start_threshold=-42dB:stop_periods=-1:stop_duration=0.55:stop_threshold=-42dB:stop_silence=0.4', '/tmp/tp.wav'); os.path.exists('/tmp/tp.wav') and os.replace('/tmp/tp.wav', f)
        d = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)).stdout); run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(f), '-ar', '16000', '/tmp/tp16.wav')
        run('whisper-cli', '-m', os.path.expanduser('~/.cache/whisper-cpp/ggml-large-v3-turbo.bin'), '-l', 'es', '-np', '-ml', '1', '-sow', '-ojf', '-of', '/tmp/tp', '/tmp/tp16.wav'); oido = [({'1': 'uno', '2': 'dos', '3': 'tres', '4': 'cuatro', '5': 'cinco'}.get(n(x['text']), n(x['text'])), x['offsets']['from'] / 1000) for x in json.loads(pathlib.Path('/tmp/tp.json').read_text(errors='ignore'))['transcription'] if n(x['text'])]
        pal, c, tot, j = [], 0, len(l), 0
        for w in l.split():   # palabra del guion → segundo oído; si whisper no la da, proporción de letras
            q = next((z for z in range(j, min(j + 4, len(oido))) if oido[z][0] == n(w)), None); s = oido[q][1] if q is not None else d * c / tot; j = q + 1 if q is not None else j; s = max(s, pal[-1][1] if pal else 0); pal.append([n(w), round(min(s, d - .1), 2)]); c += len(w) + 1
        V.append(round(t, 2)); D.append(round(d, 2)); P.append(pal); t += d + (PAUSA.get(k, []) + [.5] * 20)[i - 1]
    u = next((s for w, s in P[-1] if w.startswith('comet')), 0); fin = round(V[-1] + u, 2); T[k] = dict(V=V, D=D, P=P, fin=fin, dur=round(max(V[-1] + D[-1] + .9, fin + 3.4), 2)); print(k, T[k]['dur'], 's', V)
J.write_text(json.dumps(T, ensure_ascii=False))
