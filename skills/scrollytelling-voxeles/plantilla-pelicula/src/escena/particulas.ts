/**
 * Partículas del juego como puntos (siempre de frente a la cámara), con sus texturas de 8×8:
 * humo (generic_0..7), golpe crítico, brillo de aldeano feliz (glint) y daño.
 *
 * No guardan estado: cada cuadro se recalculan desde cero a partir del tiempo de la película.
 * Así, al regresar con el scroll, el humo "se desinfla" y las chispas vuelven a la flecha.
 */
import * as THREE from 'three'
import { imagenMC } from './texturas'

export const CELDA = { HUMO: 0, CRITICO: 8, BRILLO: 9, DAÑO: 10 } as const
const CELDAS = 16
const MAX = 1200

export class Particulas {
  readonly puntos: THREE.Points<THREE.BufferGeometry, THREE.ShaderMaterial>
  private pos = new Float32Array(MAX * 3)
  private col = new Float32Array(MAX * 4)
  private dat = new Float32Array(MAX * 2)
  private n = 0

  constructor() {
    const c = document.createElement('canvas')
    c.width = 8 * CELDAS
    c.height = 8
    const ctx = c.getContext('2d')!
    ctx.imageSmoothingEnabled = false
    const poner = (nombre: string, celda: number) => {
      const img = imagenMC(nombre)
      if (img) ctx.drawImage(img, 0, 0, img.width, img.width, celda * 8, 0, 8, 8)
    }
    for (let i = 0; i < 8; i++) poner(`particle/generic_${i}`, CELDA.HUMO + i)
    poner('particle/critical_hit', CELDA.CRITICO)
    poner('particle/glint', CELDA.BRILLO)
    poner('particle/damage', CELDA.DAÑO)
    const tex = new THREE.CanvasTexture(c)
    tex.magFilter = tex.minFilter = THREE.NearestFilter
    tex.generateMipmaps = false
    tex.colorSpace = THREE.SRGBColorSpace

    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage))
    g.setAttribute('aColor', new THREE.BufferAttribute(this.col, 4).setUsage(THREE.DynamicDrawUsage))
    g.setAttribute('aDat', new THREE.BufferAttribute(this.dat, 2).setUsage(THREE.DynamicDrawUsage))
    const mat = new THREE.ShaderMaterial({
      uniforms: { uTex: { value: tex }, uEscala: { value: 500 } },
      depthWrite: false,
      transparent: true,
      vertexShader: `attribute vec4 aColor; attribute vec2 aDat; uniform float uEscala;
        varying vec4 vColor; varying float vCelda;
        void main(){
          vec4 mv = modelViewMatrix * vec4(position, 1.0);
          gl_Position = projectionMatrix * mv;
          gl_PointSize = aDat.x * uEscala / max(0.05, -mv.z);
          vColor = aColor; vCelda = aDat.y;
        }`,
      fragmentShader: `uniform sampler2D uTex; varying vec4 vColor; varying float vCelda;
        void main(){
          vec2 uv = vec2((vCelda + gl_PointCoord.x) / ${CELDAS.toFixed(1)}, 1.0 - gl_PointCoord.y);
          vec4 c = texture2D(uTex, uv) * vColor;
          if (c.a < 0.35) discard;
          gl_FragColor = linearToOutputTexel(c);
        }`,
    })
    this.puntos = new THREE.Points(g, mat)
    this.puntos.frustumCulled = false
    this.puntos.renderOrder = 5
  }

  /** px de pantalla por bloque a 1 de distancia: alto del lienzo / (2·tan(fov/2)). */
  escala(altoPx: number, fov: number) {
    this.puntos.material.uniforms.uEscala.value = altoPx / (2 * Math.tan(THREE.MathUtils.degToRad(fov) / 2))
  }

  empezar() {
    this.n = 0
  }

  /** `tam` en bloques; `celda` del atlas de partículas; color lineal 0..1. */
  agregar(x: number, y: number, z: number, tam: number, celda: number, r = 1, g = 1, b = 1, a = 1) {
    if (this.n >= MAX) return
    const i = this.n++
    this.pos.set([x, y, z], i * 3)
    this.col.set([r, g, b, a], i * 4)
    this.dat.set([tam, celda], i * 2)
  }

  terminar() {
    const g = this.puntos.geometry
    g.setDrawRange(0, this.n)
    for (const k of ['position', 'aColor', 'aDat']) {
      const a = g.getAttribute(k) as THREE.BufferAttribute
      a.clearUpdateRanges()
      a.addUpdateRange(0, this.n * a.itemSize)
      a.needsUpdate = true
    }
  }
}

/** Aleatorio fijo por índice (para que cada partícula salga igual cada cuadro). */
export function azar(i: number, k = 0) {
  let h = Math.imul(i * 374761393 + k * 668265263, 1274126177)
  h = Math.imul(h ^ (h >>> 13), 1274126177)
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296
}
