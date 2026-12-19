// Tiempos de la voz por palabra (los escribe herramientas/tiempos.py).
import T from './tiempos.json';
type Pieza = {V: number[]; D: number[]; P: [string, number][][]; fin: number; dur: number};
const n = (s: string) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
/** t.V[i] inicio de la frase i; t.p(i, 'palabra', vez) segundo en que la dice. */
export const voz = (id: string) => { const t = (T as unknown as Record<string, Pieza>)[id]; return {...t, p: (i: number, w: string, vez = 1) => { let k = 0; for (const [a, s] of t.P[i]) if (a.startsWith(n(w)) && ++k === vez) return t.V[i] + s; throw new Error(`${id}: «${w}» no está en la frase ${i}`); }}; };
