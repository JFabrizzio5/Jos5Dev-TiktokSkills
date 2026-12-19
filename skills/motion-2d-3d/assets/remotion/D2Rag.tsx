// «¿Qué es un RAG?» (43 s): contenido de valor, explicado con una biblioteca. Escena 3D en video/tresd/rag.js.
import React from 'react';
import {Tit, Toma3D} from './D2Toma3D';
export const Rag: React.FC = () => <Toma3D bn id="rag" titulos={({V, p}) => ([
  [p(0, 'te') - 0.1, 118, [['¿Qué es', 0.1, 'sube'], ['un *RAG?', 0.45, 'golpe', 1.5]]], [V[1] - 0.15, 108, [['Te lo explico', p(0, 'te'), 'lado'], ['con una *biblioteca.', p(0, 'una') - 0.05, 'cae']]],
  [p(1, 'pero') - 0.15, 108, [['La IA leyó', V[1], 'lado'], ['medio mundo.', p(1, 'medio'), 'abre', 1.12]]], [V[2] - 0.15, 108, [['Pero *nunca', p(1, 'pero'), 'golpe', 1.2], ['a tu empresa.', p(1, 'a', 2) - 0.02, 'sube']]],
  [p(2, 'adivina') - 0.15, 108, [['¿Tus precios?', p(2, 'por') - 0.1, 'voltea']]], [V[3] - 0.15, 108, [['Adivina.', p(2, 'adivina') - 0.08, 'cae', 1.35], ['Y muy seguro.', p(2, 'y'), 'tiembla']]],
  [p(3, 'primero') - 0.1, 108, [['Un RAG hace', V[3], 'lado'], ['*otra *cosa.', p(3, 'otra'), 'golpe', 1.25]]], [V[4] - 0.15, 112, [['Primero *busca.', p(3, 'primero'), 'voltea'], ['Luego contesta.', p(3, 'luego'), 'sube']]],
  [p(4, 'y') - 0.12, 112, [['Contratos.', p(4, 'contratos') - 0.05, 'lado'], ['Manuales.', p(4, 'manuales') - 0.05, 'lado'], ['*Precios *de *hoy.', p(4, 'precios') - 0.05, 'lado']]], [V[5] - 0.15, 108, [['Y te dice', p(4, 'y'), 'sube'], ['*de *qué *página.', p(4, 'de', 2) - 0.02, 'maquina', 1.1]]],
  [V[6] - 0.15, 104, [['Tu equipo pregunta.', V[5], 'lado'], ['Nadie interrumpe.', p(5, 'no') + 0.02, 'voltea']]], [V[7] - 0.5, 108, [['Cada quien ve', V[6], 'sube'], ['*solo *lo *suyo.', p(6, 'solo'), 'golpe', 1.2]]]] as Tit[]).map(([b, t, r]): Tit => [b, t, r, {claro: () => true}])} pie={({p}) => ['¿Qué le preguntarías a tu empresa?', p(7, 'que'), 62]} />;
