// Piezas pequeñas que comparten los cinco anuncios «para empresas» (18-dic, noche): títulos por renglón, iconos en mosaico y tarjetas tipo iOS.
import React from 'react';
import {Easing, interpolate} from 'remotion';
import {ENT, INTER, Linea, REB, ap, clamp} from './D2Base';
import {Icono} from './D2Iconos';
export const N = '#1d1d1f', GRIS = '#8e8e93', CLARO = '#f5f5f7';
export const C = {violeta: 'linear-gradient(180deg,#a58bff,#6f4df0)', azul: 'linear-gradient(180deg,#5cb0ff,#1c7cf2)', verde: 'linear-gradient(180deg,#5fd47a,#2fae52)', naranja: 'linear-gradient(180deg,#ffb04d,#f58a1f)', rojo: 'linear-gradient(180deg,#ff7a70,#e5384a)', gris: 'linear-gradient(180deg,#a3a3ab,#6e6e76)'};
/** 0→1 con curva dada entre a y b. */
export const iv = (s: number, a: number, b: number, e: (n: number) => number = Easing.inOut(Easing.cubic)) => interpolate(s, [a, b], [0, 1], {...clamp, easing: e});
export const sale = (s: number, b: number, d = 0.25) => ap(s, b - d, d, ENT);
/** Interpola claves [segundo, valor] con frenado suave. */
export const pista = (s: number, k: [number, number][], e: (n: number) => number = Easing.bezier(0.5, 0, 0.1, 1)) => { if (s <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (s < k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * e((s - k[i][0]) / (k[i + 1][0] - k[i][0])); return k[k.length - 1][1]; };
/** Renglones [texto, entra]; todos salen en b. */
export const Titulo: React.FC<{s: number; b: number; y: number; t?: number; r: [string, number][]; claro?: boolean; color?: React.CSSProperties; salto?: number}> = ({s, b, y, t = 108, r, claro, color, salto = 1.16}) => <>{r.map(([x, a], i) => <Linea key={x + a} s={s} a={a} b={b} y={y + i * t * salto} t={t} color={color ?? (claro ? {color: N} : undefined)}>{x}</Linea>)}</>;
export const Mosaico: React.FC<{n: string; c: string; t?: number; redondo?: boolean; op?: number}> = ({n, c, t = 110, redondo, op = 1}) => <div style={{width: t, height: t, borderRadius: redondo ? t : t * 0.26, background: c, display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 'none', boxShadow: 'inset 0 1px 1px rgba(255,255,255,.35), 0 12px 30px rgba(0,0,0,.28)', opacity: op}}><Icono n={n} t={t * 0.56} /></div>;
/** Renglón de ajustes iOS: icono, título, apoyo y lo que vaya a la derecha. */
export const Fila: React.FC<{ic: string; c: string; a: string; b?: string; w?: number; oscuro?: boolean; der?: React.ReactNode; style?: React.CSSProperties}> = ({ic, c, a, b, w = 900, oscuro, der, style}) => <div style={{width: w, height: 172, borderRadius: 50, background: oscuro ? '#232428' : '#fff', boxShadow: oscuro ? 'inset 0 1px 0 rgba(255,255,255,.1), 0 26px 60px rgba(0,0,0,.5)' : '0 2px 6px rgba(0,0,0,.05), 0 26px 60px rgba(0,0,0,.12)', display: 'flex', alignItems: 'center', gap: 30, padding: '0 38px 0 32px', boxSizing: 'border-box', fontFamily: INTER, color: oscuro ? '#f5f5f7' : N, ...style}}><Mosaico n={ic} c={c} t={104} /><div style={{flex: 1}}><div style={{fontSize: 47, fontWeight: 600, letterSpacing: '-0.035em'}}>{a}</div>{b && <div style={{fontSize: 36, color: oscuro ? '#a0a0a8' : GRIS, letterSpacing: '-0.02em', marginTop: 4}}>{b}</div>}</div>{der}</div>;
export const Palomita: React.FC<{e: number; t?: number; c?: string}> = ({e, t = 66, c = '#30b455'}) => <div style={{width: t, height: t, borderRadius: t, background: c, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${e}) rotate(${(1 - e) * -180}deg)`, flex: 'none'}}><Icono n="checkmark_alt" t={t * 0.62} /></div>;
export const rebota = (s: number, t: number, d = 0.6) => ap(s, t, d, REB);
/** Caída con peso: 1 arriba → 0 en el piso, con un rebote corto. */
export const cae = (s: number, t: number, d = 0.45) => { const q = (s - t) / d; if (q <= 0) return 1; if (q < 1) return 1 - q * q; const k = q - 1; return k < 0.7 ? 0.014 * Math.sin((Math.PI * k) / 0.7) : 0; };
