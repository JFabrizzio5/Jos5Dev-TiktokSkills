// Montaje de las piezas 2D-3D de una sola toma: el clip limpio (video/tresd), los títulos vivos y el cierre. Cada pieza solo declara sus títulos.
import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile} from 'remotion';
import {Cierre, Lienzo, tiempo} from './D2Base';
import {N} from './D2Serie';
import {Ren, Vivos} from './D2Vivo';
import {voz} from './D2Voz';
/** [sale, tamaño, [[renglón, entra, gesto?, escala?], …], opciones]; y por defecto 150. */
export type Tit = [number, number, Ren[], {y?: number; claro?: (s: number) => boolean}?];
export const Toma3D: React.FC<{id: string; bn?: boolean; titulos: (t: ReturnType<typeof voz>) => Tit[]; pie?: (t: ReturnType<typeof voz>) => [string, number, number]; children?: (s: number, t: ReturnType<typeof voz>) => React.ReactNode}> = ({id, bn, titulos, pie, children}) => { const s = tiempo(), t = voz(id), p = pie?.(t);
  return <Lienzo s={s} dur={t.dur}><Sequence from={0} durationInFrames={Math.round((t.fin + 0.04) * 60)}><AbsoluteFill><OffthreadVideo muted src={staticFile(`tresd/${id}.mp4`)} style={{width: '100%', height: '100%', filter: bn ? 'grayscale(1) contrast(1.06)' : undefined}} /></AbsoluteFill></Sequence>{children?.(s, t)}
    {titulos(t).map(([b, tam, r, o], i) => { const c = o?.claro?.(s); return <Vivos key={i} n={i} s={s} b={b} y={o?.y ?? 150} t={tam} color={c ? '#fff' : N} acento={bn ? (c ? '#fff' : '#000') : c ? '#b3a5ff' : '#4a35cf'} tenue={bn ? (c ? '#a6a6ab' : '#77777c') : undefined} r={r} />; })}<Cierre s={s} t={t.fin} />{p && <Vivos s={s} b={t.dur} y={450} t={p[2]} r={[[p[0], p[1], 'voltea']]} color="#fff" acento="#fff" />}</Lienzo>; };
