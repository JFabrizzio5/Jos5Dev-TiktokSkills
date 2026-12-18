// «Solo texto» (5 s, sin voz): una palabra por golpe y cada una hace lo que dice. Se atora → se repite → gira 360 → fluye → CometaX. Nada más que letras.
import React from 'react';
import {AbsoluteFill, interpolate} from 'remotion';
import {Cierre, E, ENT, Lienzo, ap, blanco, clamp, letra, tiempo} from './D2Base';

const C: React.FC<{children: React.ReactNode; st?: React.CSSProperties}> = ({children, st}) => <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', ...st}}>{children}</AbsoluteFill>;
export const Arranque: React.FC<{s: number}> = ({s}) => {
  // 0–1.0 «Se atora.»: llega de golpe, intenta avanzar y se traba: las letras se amontonan contra la orilla
  const a1 = ap(s, 0, 0.28), tr = [0.42, 0.56, 0.7].reduce((a, t) => a + Math.sin(Math.PI * interpolate(s, [t, t + 0.12], [0, 1], clamp)), 0), apr = ap(s, 0.38, 0.4, E);
  // 1.0–2.0 «Se repite.»: ocho renglones que se van sumando
  const q = s - 1.0; const n = Math.min(9, Math.floor(Math.max(0, q) / 0.075) + 1);
  // 2.0–3.15 «Giro»: el texto da la vuelta completa y cambia en el canto
  const v = interpolate(s, [2.0, 3.0], [0, 360], {...clamp, easing: E}), cara = v < 90 ? 0 : v < 270 ? 1 : 2, txt = ['se repite.', 'se arregla.', 'se arregla.'][cara];
  // 3.1–4.2 «Fluye.»: onda que recorre las letras y se estira hasta salir
  const f = s - 3.1, sal = interpolate(s, [3.85, 4.2], [0, 1], {...clamp, easing: ENT});
  return <>
    {s < 1.0 && <C><div style={{...letra(210), display: 'flex', transform: `translateX(${(1 - a1) * -900 + tr * 16}px)`, filter: a1 < 0.95 ? `blur(${(1 - a1) * 30}px)` : undefined}}>{'se atora.'.split('').map((c, i) => <span key={i} style={{display: 'inline-block', whiteSpace: 'pre', transform: `translateX(${apr * (8 - i) * 17 + tr * (i % 2 ? 5 : -5)}px) rotate(${apr * ((i * 37) % 17 - 8) + tr * 3}deg) translateY(${apr * ((i * 53) % 34 - 17)}px)`, paddingBottom: '0.1em', color: '#fff'}}>{c}</span>)}</div></C>}
    {q >= 0 && s < 2.0 && Array.from({length: n}).map((_, i) => { const e = ap(q, i * 0.075, 0.25), fu = ap(q, 0.72, 0.28, ENT), k = i - 4; return <div key={i} style={{position: 'absolute', left: 0, right: 0, textAlign: 'center', top: 835 + (i % 2 ? -1 : 1) * Math.ceil(i / 2) * 205 * (1 - fu), ...letra(196), opacity: i === 0 ? 1 : (1 - fu) * (1 - Math.ceil(i / 2) * 0.17), transform: `translateX(${(1 - e) * (i % 2 ? 500 : -500) + (i ? Math.sin(q * 9 + k) * 14 : 0)}px)`, ...blanco}}>se repite.</div>; })}
    {s >= 2.0 && s < 3.1 && <C><div style={{...letra(196), transform: `rotate(${v}deg) scale(${1 - 0.3 * Math.sin((Math.PI * v) / 360)})`, color: '#fff'}}>{txt}</div></C>}
    {f >= 0 && s < 4.25 && <C><div style={{...letra(280), display: 'flex', transform: `scale(${1 + sal * 1.4})`, opacity: 1 - sal}}>{'fluye.'.split('').map((c, i) => { const e = ap(f, i * 0.04, 0.5), w = Math.sin(f * 8 - i * 0.85) * 34 * Math.max(0, 1 - f * 0.75); return <span key={i} style={{display: 'inline-block', transform: `translateY(${(1 - e) * 260 + w}px) rotate(${w * 0.16}deg)`, opacity: Math.min(1, e * 2), letterSpacing: `${sal * 0.3 - 0.055}em`, paddingBottom: '0.1em', color: `rgb(${Math.round(255 - 110 * Math.max(0, Math.sin(f * 5 - i * 0.7)))},${Math.round(255 - 125 * Math.max(0, Math.sin(f * 5 - i * 0.7)))},255)`}}>{c}</span>; })}</div></C>}
    <div style={{position: 'absolute', left: 0, right: 0, top: 700 - 40 * ap(s, 3.1, 0.5), textAlign: 'center', ...letra(84), color: '#8f93a8', opacity: ap(s, 0, 0.2) * (1 - ap(s, 1.1, 0.15) + ap(s, 2.75, 0.3)) * (1 - ap(s, 3.85, 0.2)), transform: `translateX(${tr * 6}px)`}}>Tu negocio</div>
  </>; };
export const Texto: React.FC = () => { const s = tiempo(); return <Lienzo s={s} dur={5.6}><Arranque s={s} /><Cierre s={s} t={4.15} /></Lienzo>; };
