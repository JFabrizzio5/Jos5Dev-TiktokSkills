// «¿Quién tiene tus llaves?» (41 s): de la contraseña pegada a la bóveda. Escena 3D en video/tresd/llaves.js.
import React from 'react';
import {Toma3D} from './D2Toma3D';
export const Llaves: React.FC = () => <Toma3D id="llaves" titulos={({V, p}) => [
  [V[1] - 0.1, 104, [['Tu negocio entero', 0.35], ['en una contraseña.', p(0, 'contrasena') - 0.2]]], [V[2] - 0.1, 112, [['Pegada', p(1, 'esta')], ['en un monitor.', p(1, 'en')]]], [p(2, 'hace', 2) - 0.1, 112, [['No hace falta', p(2, 'no')], ['un genio.', p(2, 'un')]]], [V[3] - 0.15, 112, [['Hace falta', p(2, 'hace', 2)], ['un descuido.', p(2, 'un', 2)]]], [V[4] - 0.15, 118, [['Cambiamos', p(3, 'cambiamos') - 0.15], ['la puerta.', p(3, 'la')]]],
  [p(4, 'cada', 2) - 0.12, 108, [['Cada quien,', V[4]], ['con su llave.', p(4, 'con')]]], [p(4, 'y', 2) - 0.12, 108, [['Cada entrada,', p(4, 'cada', 2)], ['con nombre y hora.', p(4, 'con', 2)]]], [V[5] - 0.15, 108, [['Y una copia', p(4, 'y', 2)], ['en otro lugar.', p(4, 'en', 2)]]], [p(5, 'ese') - 0.12, 108, [['Si alguien se va,', V[5]], ['su llave no abre.', p(5, 'su')]]], [V[6] - 0.15, 118, [['Ese mismo día.', p(5, 'ese')]]],
  [p(6, 'vendemos', 2) - 0.12, 112, [['No vendemos', V[6]], ['miedo.', p(6, 'miedo')]]], [V[7] - 0.4, 112, [['Vendemos', p(6, 'vendemos', 2)], ['que duermas.', p(6, 'que')]]]]} pie={({p}) => ['¿Quién tiene tus llaves hoy?', p(7, 'quien'), 76]} />;
