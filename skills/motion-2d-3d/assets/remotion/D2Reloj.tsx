// «El reloj» (40 s): nadie ve la maquinaria, todos ven la hora. Escena 3D en video/tresd/reloj.js.
import React from 'react';
import {Toma3D} from './D2Toma3D';
export const Reloj: React.FC = () => <Toma3D id="reloj" titulos={({V, p}) => [
  [p(0, 'todos') - 0.1, 112, [['Nadie ve', 0.3], ['la maquinaria.', p(0, 'la')]]], [V[1] - 0.1, 118, [['Todos ven', p(0, 'todos')], ['la hora.', p(0, 'la', 2)]]], [p(1, 'preguntas') - 0.1, 104, [['Así se debe sentir', V[1]], ['tu sistema.', p(1, 'tu')]]], [V[2] - 0.15, 118, [['Preguntas,', p(1, 'preguntas')], ['y te contesta.', p(1, 'contesta') - 0.2]]],
  [V[3] - 0.3, 112, [['Pero adentro, todo', V[2]], ['tiene que embonar.', p(2, 'tiene')]]], [V[4] - 0.1, 118, [['Todo mueve', V[3]], ['a lo demás.', p(3, 'mueven')]]], [V[5] - 0.1, 112, [['Si uno falla,', V[4]], ['se atrasa todo.', p(4, 'atrasa')]]], [p(5, 'cada') - 0.15, 112, [['Lo armamos', V[5]], ['a tu medida.', p(5, 'medida') - 0.2]]], [V[6] - 0.1, 112, [['Y lo ajustamos', p(5, 'cada')], ['cada mes.', p(5, 'mes')]]], [V[7] - 0.35, 118, [['Tú, nada más', V[6]], ['ves la hora.', p(6, 'ves')]]]]} pie={({p}) => ['¿Qué quieres que marque?', p(7, 'dinos'), 84]} />;
