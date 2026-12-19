// «¿Cuál firmaste?» (15 s, solo texto): el nombre del archivo crece hasta tapar la pantalla; queda una sola versión.
import React from 'react';
import {interpolate} from 'remotion';
import {Cierre, E, ENT, Lienzo, ap, clamp, letra, tiempo} from './D2Base';
import {Ins, Real} from './D2Toma3D';
import {Filo, Fondo, LATON, MARFIL, PLOMO, Ranura} from './D2Letras';
const R: Ins[] = [['escribe', 0, 0.95, 0.5], ['celular', 0.95, 1.65, 2], ['escribe', 1.65, 2.65, 3.0], ['anlap', 2.65, 3.5, 3], ['trituradora', 3.5, 4.1, 5], ['la', 4.1, 4.7, 5], ['firma', 4.7, 5.7, 1.5], ['firma', 5.7, 6.75, 2.0, '50% 30%'], ['monumento', 7.3, 8.95, 1], ['reloj', 9.0, 10.02, 3, '50% 30%'], ['jolap', 10.02, 11.0, 2.0], ['libros', 11.0, 12.2, 5], ['azotea', 12.2, 13.75, 2]];
const F = ['Contrato.docx', 'Contrato_final.docx', 'Contrato_final_2.docx', 'Contrato_final_2_BUENO.docx', 'Contrato_final_AHORA_SI.docx', 'Contrato_final_firmar.docx', 'Contrato_final_firmar (1).docx', 'Contrato_final_USAR_ESTE.docx', 'Contrato_final_corregido.docx', 'Copia de Contrato_final.docx', 'Contrato_final_definitivo.docx', 'Contrato_final_definitivo_2.docx'], T0 = [-0.3, 0.95, 1.65, 2.2, 2.65, 3.0, 3.28, 3.52, 3.73, 3.92, 4.09, 4.25];
export const Version: React.FC = () => { const s = tiempo(), n = T0.filter((t) => s >= t).length, rec = T0.reduce((a, t) => a + ap(s, t, 0.3), 0) - 1, ap1 = ap(s, 4.65, 0.45, E), cer = ap(s, 6.75, 0.7, E); return <Lienzo s={s} dur={16.6}><Fondo s={s} />{R.map((x, i) => <Real key={i} i={x} s={s} n={i} luz={s < 4.7 ? 0.36 : 0.62} />)}
  {s < 7.5 && F.slice(0, n).map((f, i) => { const e = ap(s, T0[i], 0.35), t = Math.min(118, 1900 / f.length), y = 900 + (i - rec) * 128 + Math.max(0, rec - 5.5) * 64 * 1, ult = i === n - 1 && s < 4.65, v = Math.min(f.length, Math.ceil((s - T0[i]) / (i < 2 ? 0.028 : 0.012))); return <div key={i} style={{position: 'absolute', left: 70, top: y + (900 - y) * cer, ...letra(t), letterSpacing: '-0.045em', color: ult ? MARFIL : PLOMO, opacity: (ult ? 1 : 0.82) * e * (1 - ap1 * 0.78) * (1 - ap(s, 7.0, 0.3, ENT)), filter: ap1 > 0.02 ? `blur(${ap1 * 5}px)` : undefined}}>{f.slice(0, v)}{ult && <span style={{display: 'inline-block', width: 6, height: t * 0.8, background: LATON, marginLeft: 8, verticalAlign: -t * 0.08, opacity: Math.floor(s * 4) % 2 ? 1 : 0.25}} />}</div>; })}
  <Ranura s={s} a={4.75} b={6.6} y={720} t={200} c="#c7c7cc">¿Cuál</Ranura><Ranura s={s} a={4.95} b={6.65} y={930} t={270} cur>firmaste?</Ranura>
  <Ranura s={s} a={7.2} b={8.75} y={760} t={170} c="#c7c7cc">Una sola</Ranura><Ranura s={s} a={7.4} b={8.8} y={930} t={250} cur>versión.</Ranura><Filo s={s} a={7.7} b={8.75} y={1230} w={520} />
  {s > 9.0 && s < 12.5 && <Ranura s={s} a={9.05} b={12.0} y={700} t={130} c="#c7c7cc">Con</Ranura>}
  <Ranura s={s} a={9.15} b={9.95} y={850} t={230} cur>fecha.</Ranura><Ranura s={s} a={10.1} b={10.9} y={860} t={200} cur>responsable.</Ranura><Ranura s={s} a={11.05} b={12.05} y={850} t={230} cur>historial.</Ranura>
  <Ranura s={s} a={12.35} b={13.4} y={860} t={118}>En un solo lugar.</Ranura><Cierre s={s} t={13.75} /></Lienzo>; };
void interpolate; void clamp;
