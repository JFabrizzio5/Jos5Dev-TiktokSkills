/**
 * Shaders de los efectos: el portal (remolino pixelado), su versión de pantalla completa para
 * cuando la cámara lo cruza, el cielo de degradado, halos y partículas cuadradas.
 */
import * as THREE from 'three'
import { rng } from './rng'

/**
 * Todos los colores del portal en un solo lugar: el remolino (oscuro, claro y destellos), el halo y
 * las partículas. Para cambiar el tema del portal basta con esto (y la textura del marco).
 */
export const PALETA_PORTAL = {
  oscuro: 0x330a7a,
  claro: 0x8f33fa,
  destello: 0xd999ff,
  halo: 0x9b4dff,
  particulas: 0xb06bff,
}

/**
 * Color tal cual, sin pasarlo a espacio lineal. Estos ShaderMaterial no convierten su salida
 * (no incluyen `colorspace_fragment`), así que con `new THREE.Color(hex)` el color se vería más
 * oscuro que el hex. Con `crudo`, el hex que escribes es el que se ve.
 */
export const crudo = (c: number | string) =>
  typeof c === 'number' ? new THREE.Color().setHex(c, THREE.LinearSRGBColorSpace) : new THREE.Color().setStyle(c, THREE.LinearSRGBColorSpace)

const HASH = `
  float hash21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }`

/**
 * Remolino del portal. `p` en "bloques": se cuantiza a 16 px por bloque y a 5 tonos, así el
 * shader se ve como pixel art animado y no como un degradado suave.
 */
const REMOLINO = `
  ${HASH}
  uniform vec3 uColA; uniform vec3 uColB; uniform vec3 uColC;
  vec3 remolino(vec2 p, float t){
    vec2 q = floor(p * 16.0) / 16.0;
    vec2 w = q + 0.22 * vec2(sin(q.y * 2.6 + t * 1.7), cos(q.x * 2.2 - t * 1.3));
    vec2 c = fract(w) - 0.5;
    float a = atan(c.y, c.x);
    float r = length(c);
    float s = sin(a * 2.0 + r * 16.0 - t * 3.2);
    float v = 0.5 + 0.5 * s;
    v = v * 0.7 + 0.3 * (0.5 + 0.5 * sin(q.x * 3.7 + q.y * 2.3 + t * 2.1));
    v += (hash21(floor(q * 16.0) + floor(t * 6.0)) - 0.5) * 0.18;
    v = floor(v * 5.0) / 4.0;
    vec3 col = mix(uColA, uColB, clamp(v, 0.0, 1.0));
    col += uColC * pow(clamp(v, 0.0, 1.0), 5.0) * 0.55;
    return col;
  }`

const coloresPortal = () => ({
  uColA: { value: crudo(PALETA_PORTAL.oscuro) },
  uColB: { value: crudo(PALETA_PORTAL.claro) },
  uColC: { value: crudo(PALETA_PORTAL.destello) },
})

/** Superficie del portal. `bloques` = ancho × alto del hueco, para que el pixelado mida 16 px por bloque. */
export function materialPortal(bloques: THREE.Vector2) {
  return new THREE.ShaderMaterial({
    transparent: true, side: THREE.DoubleSide, depthWrite: false,
    uniforms: { uTiempo: { value: 0 }, uBloques: { value: bloques }, ...coloresPortal() },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform float uTiempo; uniform vec2 uBloques; varying vec2 vUv; ${REMOLINO}
      void main(){ gl_FragColor = vec4(remolino(vUv * uBloques, uTiempo), 0.86); }`,
  })
}

/**
 * Pantalla completa al cruzar el portal. `uFuerza` 0..1 (1 = cubre todo). La orilla se cubre
 * antes que el centro y el remolino se tuerce: se siente que el portal te envuelve. Mientras
 * cubre la pantalla se cambia de zona y el corte no se ve.
 */
export function materialCruce() {
  return new THREE.ShaderMaterial({
    transparent: true, depthTest: false, depthWrite: false,
    uniforms: { uTiempo: { value: 0 }, uFuerza: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) }, ...coloresPortal() },
    vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform float uTiempo; uniform float uFuerza; uniform vec2 uRes; ${REMOLINO}
      void main(){
        vec2 f = gl_FragCoord.xy;
        vec2 uv = f / uRes;
        float borde = length((uv - 0.5) * vec2(uRes.x / uRes.y, 1.0));
        float cubre = clamp(uFuerza * 1.6 - (0.9 - borde) * 0.9 * (1.0 - uFuerza), 0.0, 1.0);
        vec2 p = (f - 0.5 * uRes) / uRes.y * 5.0;
        p += vec2(sin(p.y * 1.3 + uTiempo * 2.0), cos(p.x * 1.1 + uTiempo * 1.6)) * 0.35 * uFuerza;
        float a = atan(p.y, p.x), r = length(p);
        p += vec2(cos(a + 1.5708), sin(a + 1.5708)) * (0.6 / (r + 0.4)) * uFuerza;
        vec3 col = remolino(p, uTiempo) * (1.0 - 0.45 * smoothstep(0.3, 0.9, borde));
        gl_FragColor = vec4(col, cubre);
      }`,
  })
}

/** Cielo de degradado en una esfera que sigue a la cámara (sin niebla). */
export function materialCielo(arriba: string, horizonte: string) {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uArriba: { value: crudo(arriba) }, uHorizonte: { value: crudo(horizonte) } },
    vertexShader: 'varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform vec3 uArriba; uniform vec3 uHorizonte; varying vec3 vDir;
      void main(){
        float h = clamp(vDir.y * 1.5 + 0.1, 0.0, 1.0);
        vec3 c = mix(uHorizonte, uArriba, pow(h, 0.7));
        c = mix(c, uHorizonte * 0.8, clamp(-vDir.y * 2.0, 0.0, 1.0));
        gl_FragColor = vec4(c, 1.0);
      }`,
  })
}

let halo: THREE.CanvasTexture | null = null
/** Degradado radial blanco (halos de antorchas y portales). */
export function texturaHalo() {
  if (halo) return halo
  const c = document.createElement('canvas')
  c.width = c.height = 64
  const ctx = c.getContext('2d')!
  const gr = ctx.createRadialGradient(32, 32, 0, 32, 32, 32)
  gr.addColorStop(0, 'rgba(255,255,255,1)')
  gr.addColorStop(0.25, 'rgba(255,255,255,.4)')
  gr.addColorStop(1, 'rgba(255,255,255,0)')
  ctx.fillStyle = gr
  ctx.fillRect(0, 0, 64, 64)
  halo = new THREE.CanvasTexture(c)
  return halo
}

/**
 * Brillo redondo que siempre mira a la cámara. `alFrente`: cuánto se adelanta hacia la cámara.
 * Sin eso, el plano del brillo atraviesa los bloques de alrededor (p. ej. el marco de un portal)
 * y se ve una diagonal donde la parte de atrás queda tapada.
 */
export function halo3D(color: number, tam: number, opacidad = 0.8, alFrente = 0) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texturaHalo(), color, transparent: true, opacity: opacidad, blending: THREE.AdditiveBlending, depthWrite: false }))
  s.scale.setScalar(tam)
  if (alFrente > 0) {
    const cam = new THREE.Vector3()
    s.onBeforeRender = (_r, _e, camara) => {
      const base = (s.userData.base ??= s.position.clone()) as THREE.Vector3
      cam.setFromMatrixPosition(camara.matrixWorld)
      if (s.parent) s.parent.worldToLocal(cam)
      // Nunca más de la mitad del camino a la cámara (al acercarse, el brillo no la rebasa).
      const d = cam.distanceTo(base)
      s.position.copy(base).addScaledVector(cam.sub(base).normalize(), Math.min(alFrente, d * 0.5))
      s.updateMatrixWorld()
    }
  }
  return s
}

export type OpcParticulas = { color: number; cantidad: number; caja: [number, number, number]; vel: number; tam: number; caen?: boolean; semilla?: number }

/** Partículas cuadradas que suben (o caen) en una caja y reaparecen del otro lado. Todo en el shader. */
export function particulas(o: OpcParticulas) {
  const r = rng(o.semilla ?? o.cantidad * 7 + o.color)
  const pos = new Float32Array(o.cantidad * 3)
  const fase = new Float32Array(o.cantidad)
  for (let i = 0; i < o.cantidad; i++) {
    pos.set([(r() - 0.5) * o.caja[0], 0, (r() - 0.5) * o.caja[2]], i * 3)
    fase[i] = r()
  }
  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3))
  g.setAttribute('fase', new THREE.BufferAttribute(fase, 1))
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uTiempo: { value: 0 }, uColor: { value: crudo(o.color) }, uAlto: { value: o.caja[1] }, uVel: { value: (o.caen ? -1 : 1) * o.vel }, uTam: { value: o.tam } },
    vertexShader: `attribute float fase; uniform float uTiempo; uniform float uAlto; uniform float uVel; uniform float uTam; varying float vVida;
      void main(){ float v = fract(fase + uTiempo * uVel / uAlto); vVida = v; vec3 p = position;
      p.y += v * uAlto; p.x += sin(uTiempo * 0.7 + fase * 40.0) * 0.6; p.z += cos(uTiempo * 0.5 + fase * 30.0) * 0.6;
      vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_PointSize = uTam * 300.0 / -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 uColor; varying float vVida;
      void main(){ vec2 q = abs(gl_PointCoord - 0.5); if (max(q.x, q.y) > 0.5) discard;
      float a = sin(vVida * 3.14159); gl_FragColor = vec4(uColor * a, a); }`,
  })
  const p = new THREE.Points(g, mat)
  p.frustumCulled = false
  return p
}
