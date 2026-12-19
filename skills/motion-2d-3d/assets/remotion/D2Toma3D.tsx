// Montaje de las piezas 2D-3D de una sola toma: el clip limpio (video/tresd), los títulos por palabra y el cierre. Cada pieza solo declara sus títulos.
import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile} from 'remotion';
import {Cierre, Lienzo, tiempo} from './D2Base';
import {N, Titulo, iv} from './D2Serie';
import {voz} from './D2Voz';
/** [sale, tamaño, [[renglón, entra], …], opciones]; y por defecto 150. */
export type Tit = [number, number, [string, number][], {y?: number; claro?: (s: number) => boolean}?];
export const Toma3D: React.FC<{id: string; titulos: (t: ReturnType<typeof voz>) => Tit[]; pie?: (t: ReturnType<typeof voz>) => [string, number, number]; children?: (s: number, t: ReturnType<typeof voz>) => React.ReactNode}> = ({id, titulos, pie, children}) => { const s = tiempo(), t = voz(id), p = pie?.(t);
  return <Lienzo s={s} dur={t.dur}><Sequence from={0} durationInFrames={Math.round((t.fin + 0.04) * 60)}><AbsoluteFill><OffthreadVideo muted src={staticFile(`tresd/${id}.mp4`)} style={{width: '100%', height: '100%'}} /></AbsoluteFill></Sequence>{children?.(s, t)}
    {titulos(t).map(([b, tam, r, o], i) => <Titulo key={i} s={s} b={b} y={o?.y ?? 150} t={tam} color={{color: o?.claro?.(s) ? '#fff' : N}} r={r} />)}<Cierre s={s} t={t.fin} />{p && <Titulo s={s} b={t.dur} y={450} t={p[2]} r={[[p[0], p[1]]]} />}</Lienzo>; };
void iv;
