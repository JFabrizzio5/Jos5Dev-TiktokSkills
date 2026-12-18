// Intro de marca (sin voz, 6.6 s): un cometa entra, da dos vueltas de 360 alrededor de lo que hace CometaX, se clava en el centro y se vuelve el logo.
import React from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {Cierre, ENT, Lienzo, SAL, ap, clamp, letra, tiempo} from './D2Base';

const CX = 540, CY = 900, R = 430, A0 = -0.6, GIRA = 0.55, FINV = 3.75, CLAVA = 4.1;
const angulo = (s: number) => { const u = Math.max(0, Math.min(1, (s - GIRA) / (FINV - GIRA))); return A0 + Math.PI * 6 * (u + 0.028 * Math.sin(u * Math.PI * 6)); };   // tres vueltas con pulso de velocidad
const pos = (s: number): [number, number] => { if (s < GIRA) { const k = ap(s, 0, GIRA, SAL), x1 = CX + Math.cos(A0) * R, y1 = CY + Math.sin(A0) * R; return [x1 + (1 - k) * 700, y1 - (1 - k) * 900]; } const a = angulo(s), r = R * (1 - interpolate(s, [FINV, CLAVA], [0, 1], {...clamp, easing: ENT})), g = a + (s > FINV ? (s - FINV) * 9 : 0); return [CX + Math.cos(g) * r, CY + Math.sin(g) * r]; };
const TX = ['Arquitectura.', 'Desarrollo.', 'Mantenimiento.'];
export const Cometa: React.FC = () => { const s = tiempo(); const N = 70, [x, y] = pos(s), o = 1 - ap(s, CLAVA, 0.12), fl = interpolate(s, [CLAVA - 0.05, CLAVA + 0.06, CLAVA + 0.7], [0, 1, 0], clamp), anillo = ap(s, CLAVA, 0.9, SAL);
  const seg = Array.from({length: N}, (_, i) => pos(Math.max(0, s - i * 0.0115)));
  return <Lienzo s={s} dur={6.6}>
    <div style={{position: 'absolute', left: CX - R, top: CY - R, width: R * 2, height: R * 2, borderRadius: R, border: '2px solid rgba(160,145,255,.16)', boxSizing: 'border-box', opacity: ap(s, GIRA, 0.8) * (1 - ap(s, FINV, 0.2))}} />
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, opacity: o}}><g style={{filter: 'blur(16px)'}}>{seg.slice(1).map((p, i) => <line key={i} x1={seg[i][0]} y1={seg[i][1]} x2={p[0]} y2={p[1]} stroke="#7c66ff" strokeWidth={46 * (1 - i / N)} strokeLinecap="round" opacity={0.5 * (1 - i / N)} />)}</g>{seg.slice(1).map((p, i) => <line key={i} x1={seg[i][0]} y1={seg[i][1]} x2={p[0]} y2={p[1]} stroke={i < 14 ? '#fff' : '#cfc5ff'} strokeWidth={15 * (1 - i / N) ** 1.3} strokeLinecap="round" opacity={(1 - i / N) ** 1.4} />)}</svg>
    <div style={{position: 'absolute', left: x - 170, top: y - 170, width: 340, height: 340, background: 'radial-gradient(circle,#fff 0%,rgba(214,204,255,.85) 7%,rgba(124,102,255,.38) 24%,transparent 62%)', opacity: o}} />
    {TX.map((t, i) => { const a = 0.75 + i * 1.02, b = i === 2 ? FINV + 0.12 : a + 1.02; if (s < a || s > b) return null; const e = ap(s, a, 0.55, SAL), q = interpolate(s, [b - 0.2, b], [0, 1], {...clamp, easing: ENT}); return <AbsoluteFill key={t} style={{alignItems: 'center'}}><div style={{position: 'absolute', top: CY - 66, ...letra(112), color: '#fff', transform: `rotate(${(1 - e) * -50 + q * 60}deg) scale(${(0.7 + 0.3 * e) * (1 - q * 0.5)})`, opacity: Math.min(1, e * 1.8) * (1 - q)}}>{t}</div></AbsoluteFill>; })}
    <div style={{position: 'absolute', left: CX - 900, top: CY - 900, width: 1800, height: 1800, borderRadius: 900, border: `${10 * (1 - anillo)}px solid #cfc5ff`, boxSizing: 'border-box', transform: `scale(${anillo})`, opacity: s > CLAVA ? 1 - anillo : 0}} />
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 47%,#fff,rgba(170,152,255,.7) 22%,transparent 46%)', opacity: fl * 0.55}} />
    <Cierre s={s} t={CLAVA + 0.06} />
  </Lienzo>; };
