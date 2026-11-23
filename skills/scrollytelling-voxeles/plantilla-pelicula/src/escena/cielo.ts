/**
 * Cielo de mañana como el del juego: degradado de horizonte a cenit con el resplandor del amanecer
 * hacia el sol, el sol con su textura y las nubes "rápidas" (un plano con clouds.png, cada píxel
 * de la textura mide 12 bloques). Todo sigue a la cámara, así nunca se llega a la orilla.
 */
import * as THREE from 'three'
import { texturaMC } from './texturas'

/** Colores de cielo y niebla de las planicies de día (en hex, tal como se ven). */
export const CIELO = { cenit: 0x78a7ff, horizonte: 0xc3d9ff, amanecer: 0xffb27a }
/** Hacia dónde está el sol (al este y bajo: luz de mañana a contraluz del creeper). */
export const DIR_SOL = new THREE.Vector3(1, 0.32, 0.18).normalize()

/** Color tal cual el hex (los ShaderMaterial de aquí no convierten la salida a sRGB). */
const crudo = (c: number) => new THREE.Color().setHex(c, THREE.LinearSRGBColorSpace)

export class Cielo {
  readonly grupo = new THREE.Group()
  private nubes: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial>
  private sol: THREE.Mesh

  constructor() {
    const esfera = new THREE.Mesh(
      new THREE.SphereGeometry(600, 24, 16),
      new THREE.ShaderMaterial({
        side: THREE.BackSide, depthWrite: false, fog: false,
        uniforms: { uCenit: { value: crudo(CIELO.cenit) }, uHorizonte: { value: crudo(CIELO.horizonte) }, uAmanecer: { value: crudo(CIELO.amanecer) }, uSol: { value: DIR_SOL } },
        vertexShader: 'varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
        fragmentShader: `uniform vec3 uCenit; uniform vec3 uHorizonte; uniform vec3 uAmanecer; uniform vec3 uSol; varying vec3 vDir;
          void main(){
            vec3 d = normalize(vDir);
            float h = clamp(d.y, -1.0, 1.0);
            vec3 c = mix(uHorizonte, uCenit, smoothstep(0.0, 0.45, h));
            // Abajo del horizonte, el horizonte un poco más oscuro (por si se ve entre las lomas).
            c = mix(c, uHorizonte * 0.85, smoothstep(0.0, -0.2, h));
            // Resplandor del amanecer: abanico pegado al horizonte, más fuerte hacia el sol.
            float haciaSol = max(dot(normalize(vec3(d.x, 0.0, d.z)), normalize(vec3(uSol.x, 0.0, uSol.z))), 0.0);
            float banda = exp(-abs(h - 0.04) * 9.0);
            c = mix(c, uAmanecer, pow(haciaSol, 3.0) * banda * 0.75);
            gl_FragColor = vec4(c, 1.0);
          }`,
      }),
    )
    esfera.renderOrder = -2
    this.grupo.add(esfera)

    const texSol = texturaMC('environment/sun')
    this.sol = new THREE.Mesh(
      new THREE.PlaneGeometry(60, 60),
      new THREE.MeshBasicMaterial({ map: texSol, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true }),
    )
    this.sol.position.copy(DIR_SOL).multiplyScalar(500)
    this.sol.lookAt(0, 0, 0)
    this.sol.renderOrder = -1
    this.grupo.add(this.sol)

    const texNubes = texturaMC('environment/clouds', true)
    const tam = 2400
    texNubes.repeat.set(tam / (256 * 12), tam / (256 * 12))
    this.nubes = new THREE.Mesh(
      new THREE.PlaneGeometry(tam, tam).rotateX(Math.PI / 2),
      new THREE.MeshBasicMaterial({ map: texNubes, transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide, alphaTest: 0.1 }),
    )
    this.nubes.renderOrder = -1
  }

  /** Las nubes van en la escena (con niebla) a 40 bloques sobre el piso. */
  get capaNubes() {
    return this.nubes
  }

  actualizar(camara: THREE.Camera, tiempo: number, alturaNubes: number) {
    this.grupo.position.copy(camara.position)
    this.nubes.position.set(camara.position.x, alturaNubes, camara.position.z)
    // Se mueven despacio hacia el oeste, como en el juego; el desplazamiento compensa el seguir a la cámara.
    const t = this.nubes.material.map!
    t.offset.set((camara.position.x + tiempo * 1.2) / (256 * 12), camara.position.z / (256 * 12))
  }
}
