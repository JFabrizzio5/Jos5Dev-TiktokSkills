// Curvas y reloj. Todo se calcula solo con el segundo actual: así cualquier cuadro se puede pedir suelto.
import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
export const INTER = 'Inter, -apple-system, "Segoe UI", Roboto, sans-serif';
export const tiempo = () => useCurrentFrame() / useVideoConfig().fps;
export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const E = Easing.bezier(0.32, 0, 0.06, 1), SAL = Easing.bezier(0.16, 1, 0.3, 1), ENT = Easing.bezier(0.6, 0, 0.9, 0.3), REB = Easing.bezier(0.34, 1.45, 0.5, 1);
/** 0→1 entre t y t+d. */
export const ap = (s: number, t: number, d = 0.6, e = SAL) => interpolate(s, [t, t + d], [0, 1], {...clamp, easing: e});
