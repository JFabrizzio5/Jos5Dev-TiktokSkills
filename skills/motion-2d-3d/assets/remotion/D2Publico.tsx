// «Público en general» (41 s): programa de lealtad. Escena 3D en video/tresd/publico.js.
import React from 'react';
import {Tit, Toma3D} from './D2Toma3D';
export const Publico: React.FC = () => <Toma3D bn id="publico" titulos={({V, p}) => ([
  [p(0, 'para') - 0.1, 108, [['¿Cómo se llama', 0.05, 'sube'], ['tu *mejor *cliente?', p(0, 'tu'), 'lado']]], [V[1] - 0.15, 112, [['Para tu sistema:', p(0, 'para'), 'sube', 0.85], ['público en general.', p(0, 'publico') - 0.05, 'maquina', 0.95]]],
  [p(1, 'y') + 0.3, 112, [['Compra', V[1], 'lado'], ['cada semana.', p(1, 'cada'), 'abre']]], [V[2] - 0.15, 112, [['Nadie', p(1, 'nadie') - 0.05, 'golpe', 1.2], ['se lo reconoce.', p(1, 'se') - 0.03, 'sube']]],
  [p(2, 'cada') - 0.1, 112, [['Dale una cuenta', V[2], 'lado'], ['*con *su *nombre.', p(2, 'con'), 'voltea']]], [p(2, 'y') - 0.1, 124, [['Cada visita *suma.', p(2, 'cada'), 'sube', 0.9]]], [V[3] - 0.15, 108, [['Su beneficio', p(2, 'su', 2), 'sube'], ['se calcula solo.', p(2, 'se'), 'lado']]],
  [p(3, 'y') + 0.2, 112, [['Sabes quién', V[3], 'sube'], ['*vuelve.', p(3, 'vuelve') - 0.05, 'voltea', 1.3]]], [V[4] - 0.15, 112, [['Y quién', p(3, 'quien', 2) - 0.1, 'sube'], ['dejó de volver.', p(3, 'dejo'), 'abre']]],
  [p(4, 'con') + 0.2, 112, [['A ese le escribes', V[4], 'lado'], ['*a *tiempo.', p(4, 'a', 2) - 0.05, 'golpe', 1.25]]], [V[5] - 0.15, 112, [['Con algo que', p(4, 'con') + 0.35, 'sube'], ['sí le importa.', p(4, 'si'), 'lado']]],
  [p(5, 'es', 2) - 0.1, 108, [['No es regalar', V[5], 'sube'], ['descuentos.', p(5, 'descuentos') - 0.05, 'tacha']]], [V[6] - 0.15, 108, [['Es reconocer', p(5, 'es', 2), 'lado'], ['*a *quien *te *sostiene.', p(5, 'a'), 'sube', 0.95]]],
  [p(6, 'y') - 0.08, 108, [['Con tu marca.', V[6], 'sube'], ['En todas tus', p(6, 'en'), 'lado'], ['*sucursales.', p(6, 'sucursales') - 0.05, 'voltea', 1.1]]], [V[7] - 0.45, 108, [['Nosotros', p(6, 'nosotros'), 'sube'], ['lo mantenemos.', p(6, 'lo'), 'lado']]]] as Tit[]).map(([b, t, r]): Tit => [b, t, r, {claro: () => true}])} pie={({p}) => ['¿Quién es tu mejor cliente?', p(7, 'quien'), 76]} />;
