// Ejemplo de 5 frases. Cada escena vive de una frase a la siguiente y sus objetos entran en el renglón que los nombra.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {REB, ap, tiempo} from './Base';
import {type Datos} from './Kit';
import {AMA, Esc, Etq, Lose, Marco, ROJ, VER} from './Marco';
import {C, Db, Nav, Rev, Srv} from './Piezas';
import J from './ejemplo.json';
const D = J as unknown as Datos, a0 = (k: number) => D.frases[k]?.[0] ?? D.dur, W = (k: number, i: number) => D.filas![k][i];
export const DUR = D.dur; const FI = D.frases.length - 1;
export const Ejemplo: React.FC = () => { const s = tiempo(), p = (k: number, i: number, d = 0) => ap(s, W(k, i) - 0.06 + d, 0.38, REB), ya = (k: number, i: number, d = 0) => s > W(k, i) + d;
  const S = (k: number, hijos: React.ReactNode) => <Esc s={s} a={k ? a0(k) - 0.05 : -1} b={a0(k + 1) - 0.05}>{hijos}</Esc>;
  return <Marco s={s} d={D} dia={[a0(1) - 0.12, a0(FI) - 0.12]} tap={W(FI, 1) - 0.1} noche={<AbsoluteFill style={{background: 'radial-gradient(1200px 1100px at 50% 24%,#2b2f86 0,#141643 48%,#080a1e 100%)'}} />}>
    {S(0, <><Nav x={120} y={350} w={840} h={330}><div style={{padding: '70px 60px', fontSize: 72, fontWeight: 800, letterSpacing: '-0.05em', color: '#8d88a8'}}>Cargando…</div></Nav><Etq s={s} a={W(0, 1)} x={190} y={740} w={700} t="No es el servidor" f={ROJ} tam={64} g={-3} /></>)}
    {S(1, <><Db x={780} y={400} w={250} t="La base" />{[0, 1, 2].map((i) => <C key={i} x={90} y={360 + i * 150} w={480} h={126} e={p(1, i)} tam={56} t="¿Cuánto cuesta?" />)}</>)}
    {S(2, <><Lose x={300} y={470} ic="bolt_fill" t="Redis" tam={220} e={p(2, 0)} /><C x={520} y={360} w={460} h={300} e={p(2, 1)} f="#1d3b32" c="#fff" b="#a5704a"><span style={{fontSize: 54}}>Precio</span><span style={{fontSize: 110, color: AMA}}>$24</span></C><Etq s={s} a={W(2, 2)} x={140} y={760} w={800} t="Caché en memoria" f={VER} tam={64} /></>)}
    {S(3, <><Rev s={s} a={W(3, 0)} />{['La base', 'El pizarrón'].map((t, i) => <C key={t} x={80 + i * 480} y={470} w={440} h={300} f={i ? '#1d3b32' : '#5a35e0'} c="#fff"><span style={{fontSize: 50}}>{t}</span><span style={{fontSize: 110, color: AMA}}>{ya(3, i ? 3 : 1, 0.3) ? '$25' : '$24'}</span></C>)}</>)}
    {s >= a0(FI) - 0.12 && <Srv s={s} x={540} y={380} w={300} n={3} e={p(FI, 0)} />}</Marco>; };
