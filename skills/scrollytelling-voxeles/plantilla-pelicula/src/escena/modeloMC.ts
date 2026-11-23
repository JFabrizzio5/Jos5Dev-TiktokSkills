/**
 * Modelos de entidades con las medidas y UV del juego (creeper, jugador, dragón).
 *
 * En los modelos del juego 1 unidad = 1 px = 1/16 de bloque, la y crece hacia abajo y la criatura
 * mira hacia −z. Aquí se pasan a three.js girando 180° sobre x: (x, y, z) → (x, −y, −z). Es un giro,
 * no un espejo, así que la criatura queda mirando a +z, con su izquierda en +x, y las texturas no se
 * voltean. Las rotaciones de cada parte quedan (x, −y, −z) en orden ZYX, como en el juego.
 *
 * Cada caja reparte su textura como en el juego a partir de (u, v): fila de arriba con la cara de
 * arriba y la de abajo; fila de abajo con lado derecho, frente, lado izquierdo y espalda.
 */
import * as THREE from 'three'

export type P3 = [number, number, number]
const PX = 1 / 16
/** Sombra por cara en el orden de BoxGeometry (+x, −x, +y, −y, +z, −z). */
const SOMBRA = [0.8, 0.8, 1, 0.5, 0.9, 0.7]

/**
 * Caja centrada de w×h×d píxeles con las UV del juego. `espejo` voltea la textura (como `mirror()`
 * del juego: cambia los lados y voltea cada cara); `infla` agranda la caja sin mover la textura
 * (capas de encima de la skin).
 */
export function cajaGeo(w: number, h: number, d: number, u: number, v: number, texW: number, texH: number, espejo = false, infla = 0): THREE.BufferGeometry {
  const g = new THREE.BoxGeometry(Math.max(w + 2 * infla, 0.001) * PX, Math.max(h + 2 * infla, 0.001) * PX, Math.max(d + 2 * infla, 0.001) * PX)
  const izq: [number, number, number, number] = [u + d + w, v + d, d, h]
  const der: [number, number, number, number] = [u, v + d, d, h]
  const zonas: [number, number, number, number][] = [
    espejo ? der : izq, // +x: izquierda de la criatura
    espejo ? izq : der, // −x: derecha
    [u + d, v, w, d], // arriba
    [u + d + w, v, w, d], // abajo
    [u + d, v + d, w, h], // frente
    [u + d + w + d, v + d, w, h], // espalda
  ]
  const uv = g.attributes.uv as THREE.BufferAttribute
  const color = new Float32Array(uv.count * 3)
  for (let cara = 0; cara < 6; cara++) {
    const [x0, y0, ancho, alto] = zonas[cara]
    for (let k = 0; k < 4; k++) {
      const i = cara * 4 + k
      const su = espejo ? 1 - uv.getX(i) : uv.getX(i)
      uv.setXY(i, (x0 + su * ancho) / texW, 1 - (y0 + (1 - uv.getY(i)) * alto) / texH)
      color.set([SOMBRA[cara], SOMBRA[cara], SOMBRA[cara]], i * 3)
    }
  }
  g.setAttribute('color', new THREE.BufferAttribute(color, 3))
  return g
}

/** Caja de un modelo del juego: esquina `o` y tamaño `t` en px con la y hacia abajo, textura desde `uv`. */
export type Caja = { o: P3; t: P3; uv: [number, number]; espejo?: boolean; infla?: number }
/** Parte del modelo: pivote `pos` (px, coordenadas del juego), giro inicial y sus cajas e hijos. */
export type Parte = { pos?: P3; rot?: P3; cajas: Caja[]; hijos?: Record<string, Parte> }

/** Pasa un punto del modelo del juego (px, y abajo, mira a −z) a three (bloques, y arriba, mira a +z). */
export const aThree = (p: P3) => new THREE.Vector3(p[0] * PX, -p[1] * PX, -p[2] * PX)

/** Pone un giro del juego (x, y, z en orden ZYX) en un objeto de three. */
export function girar(o: THREE.Object3D, x: number, y: number, z: number) {
  o.rotation.set(x, -y, -z, 'ZYX')
}

/**
 * Arma un modelo: devuelve el grupo raíz y cada parte por nombre (los hijos con `padre.hijo`),
 * para animarlas. `materiales(caja)` elige el material de cada caja.
 */
export function armarModelo(partes: Record<string, Parte>, texW: number, texH: number, material: (c: Caja) => THREE.Material) {
  const raiz = new THREE.Group()
  const piezas: Record<string, THREE.Group> = {}
  const armar = (nombre: string, p: Parte, padre: THREE.Object3D) => {
    const g = new THREE.Group()
    g.position.copy(aThree(p.pos ?? [0, 0, 0]))
    const r = p.rot ?? [0, 0, 0]
    girar(g, r[0], r[1], r[2])
    for (const c of p.cajas) {
      const geo = cajaGeo(c.t[0], c.t[1], c.t[2], c.uv[0], c.uv[1], texW, texH, c.espejo, c.infla)
      const m = new THREE.Mesh(geo, material(c))
      m.position.copy(aThree([c.o[0] + c.t[0] / 2, c.o[1] + c.t[1] / 2, c.o[2] + c.t[2] / 2]))
      g.add(m)
    }
    padre.add(g)
    piezas[nombre] = g
    for (const [n, h] of Object.entries(p.hijos ?? {})) armar(`${nombre}.${n}`, h, g)
  }
  for (const [n, p] of Object.entries(partes)) armar(n, p, raiz)
  return { raiz, piezas }
}

/**
 * Material de entidad: textura con la sombra por cara, la luz del lugar (`color`) y efectos del juego:
 *   uBlanco  parpadeo blanco (creeper a punto de explotar)
 *   uRojo    tinte rojo al recibir daño
 *   uDisuelve + uMascara  se deshace siguiendo el ruido de una textura (muerte del dragón)
 *   uOjos    capa que brilla sola (ojos del dragón)
 */
export function materialEntidad(tex: THREE.Texture | null, opc: { mascara?: THREE.Texture | null; ojos?: THREE.Texture | null; alphaTest?: number } = {}) {
  const u = {
    uBlanco: { value: 0 }, uRojo: { value: 0 }, uDisuelve: { value: 0 },
    uMascara: { value: opc.mascara ?? null }, uOjos: { value: opc.ojos ?? null },
  }
  const mat = new THREE.MeshBasicMaterial({ map: tex, vertexColors: true, alphaTest: opc.alphaTest ?? 0.1, side: THREE.DoubleSide })
  const defs: string[] = []
  if (opc.mascara) defs.push('#define USA_MASCARA')
  if (opc.ojos) defs.push('#define USA_OJOS')
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u)
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `${defs.join('\n')}\n#include <common>\nuniform float uBlanco; uniform float uRojo; uniform float uDisuelve; uniform sampler2D uMascara; uniform sampler2D uOjos;`)
      .replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
        #ifdef USA_MASCARA
          if (uDisuelve > 0.0 && texture2D(uMascara, vMapUv).a < uDisuelve) discard;
        #endif`)
      .replace('#include <fog_fragment>', `gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(1.0, 0.15, 0.1), uRojo * 0.55);
        gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(1.0), uBlanco);
        #ifdef USA_OJOS
          vec4 ojos = texture2D(uOjos, vMapUv);
          gl_FragColor.rgb += ojos.rgb * ojos.a * 1.4;
        #endif
        #include <fog_fragment>`)
  }
  mat.customProgramCacheKey = () => defs.join(',')
  return { mat, u }
}
