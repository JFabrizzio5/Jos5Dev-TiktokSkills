// «Son cinco minutos» (16 s, solo texto): 5 min × 20 veces × 24 días = 40 horas al mes. La cuenta se arma a la vista.
import React from 'react';
import {Cierre, E, ENT, Lienzo, ap, letra, tiempo} from './D2Base';
import {Ins, Real} from './D2Toma3D';
import {Filo, Fondo, LATON, MARFIL, PLOMO, Ranura, Rodillo} from './D2Letras';
const R: Ins[] = [['reloj', 0, 0.95, 0.5, '50% 30%'], ['reloj', 0.95, 1.95, 1.0, '50% 60%'], ['escribe', 4.55, 5.45, 2], ['celular', 5.45, 6.3, 3], ['la', 6.3, 7.1, 2], ['maneja', 7.1, 8.0, 1], ['arena', 8.0, 9.0, 1], ['piensa', 9.0, 10.02, 1.0, '50% 25%'], ['cuenta', 10.02, 10.95, 2], ['dolares', 10.95, 12.0, 3.0], ['la', 12.0, 12.6, 2.0], ['baranda', 12.6, 14.1, 4]];
export const Cinco: React.FC = () => { const s = tiempo(), q = s - 1.95, junta = ap(s, 4.0, 0.55, E); return <Lienzo s={s} dur={17}><Fondo s={s} />{R.map((x, i) => <Real key={i} i={x} s={s} n={i} luz={i < 2 ? 0.7 : 0.62} />)}
  <Ranura s={s} a={-0.45} b={1.65} y={700} t={170} c="#c7c7cc">Son</Ranura><Ranura s={s} a={-0.3} b={1.7} y={850} t={290} cur>cinco</Ranura><Ranura s={s} a={-0.1} b={1.75} y={1110} t={170} c="#c7c7cc">minutos.</Ranura>
  {q > 0 && s < 4.6 && Array.from({length: 20}).map((_, i) => { const f = Math.floor(i / 4), c = i % 4, t0 = i * 0.062, e = ap(q, t0, 0.5), x = 165 + c * 250, y = 640 + f * 170; return <div key={i} style={{position: 'absolute', left: x + (540 - x) * junta, top: y + (960 - y) * junta, transform: `translate(-50%,-50%) translateY(${(1 - e) * 60}px) scale(${(1 - junta * 0.6)})`, ...letra(92), paddingBottom: 0, color: i === Math.min(19, Math.floor(q / 0.062)) ? LATON : MARFIL, opacity: Math.min(1, e * 1.5) * (1 - ap(s, 4.35, 0.2))}}>5<span style={{fontSize: 44, color: PLOMO, letterSpacing: '-0.02em'}}> min</span></div>; })}
  <Ranura s={s} a={2.0} b={3.95} y={330} t={100}>Veinte veces al día.</Ranura>
  {s > 4.35 && s < 9.0 && <Rodillo s={s} k={[[4.35, 0], [5.2, 100], [6.35, 100], [7.5, 2400]]} cifras={4} y={790} t={s < 6.35 ? 330 : 330} op={ap(s, 4.35, 0.25) * (1 - ap(s, 7.85, 0.3, ENT))} />}
  <Ranura s={s} a={4.7} b={6.05} y={1150} t={96} c="#c7c7cc">minutos al día</Ranura><Ranura s={s} a={6.3} b={7.8} y={1150} t={96} c="#c7c7cc">minutos al mes</Ranura><Ranura s={s} a={6.3} b={7.8} y={600} t={72} cur>24 días de trabajo</Ranura>
  <Ranura s={s} a={8.05} b={9.75} y={760} t={270} cur>40 horas.</Ranura><Filo s={s} a={8.5} b={9.7} y={1130} w={560} /><Ranura s={s} a={8.75} b={9.75} y={1170} t={84} c="#c7c7cc">Una semana completa.</Ranura>
  <Ranura s={s} a={10.1} b={11.75} y={790} t={150} c="#c7c7cc">La pagas</Ranura><Ranura s={s} a={10.35} b={11.8} y={960} t={200} cur>cada mes.</Ranura>
  <Ranura s={s} a={12.1} b={13.75} y={790} t={130} c="#c7c7cc">Que la trabaje</Ranura><Ranura s={s} a={12.4} b={13.8} y={940} t={200} cur>el sistema.</Ranura><Cierre s={s} t={14.1} /></Lienzo>; };
