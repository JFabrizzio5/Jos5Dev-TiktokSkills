// Lo común de las piezas «2D con un solo momento 3D» (19-dic): fondo negro, títulos vivos, tarjetas claras y la ventana donde entra el clip 3D de video/tresd/momentos.js.
import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile} from 'remotion';
import {Cierre, ENT, INTER, Lienzo, SAL, ap, tiempo} from './D2Base';
import {Ren, Vivos} from './D2Vivo';
import {voz} from './D2Voz';
export type T = ReturnType<typeof voz>;
/** Pixeles por unidad 3D cuando la cámara está plana a 36: así lo dibujado en 2D cae exacto sobre el primer cuadro del clip. */
export const U = 1920 / (2 * 36 * Math.tan((13.5 * Math.PI) / 180));
/** [sale, tamaño, renglones, y?] */
export type Ti = [number, number, Ren[], number?];
export const Pieza: React.FC<{id: string; m: [number, number]; ti: (t: T) => Ti[]; pie: (t: T) => [string, number, number]; children: (s: number, t: T) => React.ReactNode}> = ({id, m, ti, pie, children}) => { const s = tiempo(), t = voz(id), p = pie(t), a = t.V[m[0]] - 0.35, b = t.V[m[1]] - 0.1;
  return <Lienzo s={s} dur={t.dur}><AbsoluteFill style={{background: 'radial-gradient(900px 1000px at 50% 52%,#121215 0%,#000 80%)'}} />{s < t.fin && children(s, t)}<Sequence from={Math.round(a * 60)} durationInFrames={Math.round(b * 60) - Math.round(a * 60)}><AbsoluteFill style={{background: '#000'}}><OffthreadVideo muted src={staticFile(`tresd/${id}.mp4`)} style={{width: '100%', height: '100%'}} /></AbsoluteFill></Sequence>
    {ti(t).map(([f, tam, r, y = 170], i) => <Vivos key={i} n={i} s={s} b={f} y={y} t={tam} r={r} color="#a9a9b0" acento="#fff" />)}<Cierre s={s} t={t.fin} /><Vivos s={s} b={t.dur} y={450} t={p[2]} r={[[p[0], p[1], 'voltea']]} color="#fff" acento="#fff" /></Lienzo>; };
/** Entra en a con resorte suave y sale en b. */
export const va = (s: number, a: number, b = 999, d = 0.5) => ap(s, a, d, SAL) * (1 - ap(s, b - 0.24, 0.24, ENT));
export const Caja: React.FC<{x: number; y: number; w: number; h: number; e: number; r?: number; giro?: number; oscura?: boolean; st?: React.CSSProperties; children?: React.ReactNode}> = ({x, y, w, h, e, r = 44, giro = 0, oscura, st, children}) => e <= 0.002 ? null : <div style={{position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, borderRadius: r, background: oscura ? '#1f1f23' : '#f6f6f8', color: oscura ? '#f5f5f7' : '#0c0c0e', fontFamily: INTER, boxSizing: 'border-box', boxShadow: oscura ? 'inset 0 1px 0 rgba(255,255,255,.12)' : '0 30px 80px rgba(0,0,0,.55)', opacity: Math.min(1, e * 1.6), transform: `translateY(${(1 - e) * 70}px) rotate(${giro}deg) scale(${0.86 + 0.14 * e})`, ...st}}>{children}</div>;
export const Marca: React.FC<{x: number; y: number; t: number; e: number; si?: boolean; c?: string}> = ({x, y, t, e, si = true, c = '#6f4df0'}) => e <= 0.002 ? null : <svg width={t} height={t} viewBox="0 0 100 100" style={{position: 'absolute', left: x - t / 2, top: y - t / 2, transform: `scale(${e})`}}><circle cx={50} cy={50} r={48} fill={si ? c : '#2b2b30'} />{si ? <path d="M28 52 L44 68 L73 34" fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={80} strokeDashoffset={80 * (1 - e)} /> : <path d="M34 34 L66 66 M66 34 L34 66" stroke="#fff" strokeWidth={10} strokeLinecap="round" />}</svg>;
export const txt = (t: number, c = '#0c0c0e', w = 640): React.CSSProperties => ({fontFamily: INTER, fontSize: t, fontWeight: w, letterSpacing: '-0.045em', color: c, lineHeight: 1.08, whiteSpace: 'pre'});
