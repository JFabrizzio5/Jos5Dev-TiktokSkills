// «El tarjetero» (40 s): registro de crédito a clientes; no mueve dinero. Escena 3D en video/tresd/credito3d.js.
import React from 'react';
import {Toma3D} from './D2Toma3D';
export const Credito3d: React.FC = () => <Toma3D bn id="credito3d" real={({V, p}) => [['escribe', p(0, 'cabeza') - 0.05, V[1] - 0.2, 4], ['celular', p(4, 'recordatorio') - 0.05, p(4, 'recordatorio') + 0.95, 3], ['cuenta', p(5, 'alguien') - 0.1, p(5, 'alguien') + 0.95, 5]]} titulos={({V, p}) => [
  [p(0, 'y') - 0.08, 132, [['¿Vendes', 0.1, 'lado'], ['*a *crédito?', 0.3, 'golpe', 1.15]], {y: 96}], [V[1] - 0.15, 108, [['¿Y el registro?', p(0, 'el'), 'sube'], ['En tu cabeza.', p(0, 'en') - 0.05, 'onda', 1.1]], {y: 110}],
  [V[2] - 0.15, 112, [['¿Quién debe?', V[1], 'cae'], ['¿Cuánto?', p(1, 'cuanto'), 'golpe', 1.1], ['¿Desde cuándo?', p(1, 'desde'), 'lado']]],
  [p(2, 'su') - 0.1, 108, [['Cada cliente,', V[2], 'sube'], ['*una *tarjeta.', p(2, 'una'), 'voltea', 1.2]]], [V[3] - 0.15, 104, [['Compra. Abonos.', p(2, 'compra') - 0.1, 'lado'], ['La fecha que sigue.', p(2, 'la'), 'maquina']]],
  [p(3, 'lleva') - 0.08, 108, [['No mueve dinero.', V[3] + 0.1, 'sube']]], [V[4] - 0.15, 108, [['*Lleva *el *registro.', p(3, 'lleva'), 'lado'], ['Y te avisa.', p(3, 'y'), 'tiembla', 1.15]]],
  [p(4, 'antes') - 0.1, 108, [['Un recordatorio', V[4] + 0.1, 'sube'], ['amable.', p(4, 'amable') - 0.05, 'onda', 1.2]], {fijo: true}], [p(4, 'no') - 0.1, 108, [['*Antes', p(4, 'antes'), 'golpe', 1.4], ['de que se atrase.', p(4, 'de'), 'lado']], {fijo: true}], [V[5] - 0.15, 132, [['No después.', p(4, 'no'), 'tacha']], {fijo: true}],
  [p(5, 'ves') - 0.1, 112, [['¿Te piden más?', V[5] + 0.1, 'voltea']]], [V[6] - 0.15, 108, [['Ves su *historial.', p(5, 'ves'), 'lado'], ['No su cara.', p(5, 'no'), 'golpe', 1.15]]],
  [p(6, 'el') - 0.08, 112, [['Una sucursal.', V[6], 'sube'], ['O *veinte.', p(6, 'o') , 'golpe', 1.4]]], [V[7] - 0.5, 108, [['El mismo', p(6, 'el'), 'lado'], ['*registro.', p(6, 'registro') - 0.05, 'cae', 1.25]]]]} pie={({p}) => ['¿Cuánto te deben hoy?', p(7, 'cuanto'), 84]} />;
