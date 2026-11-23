# Extras que están en Jos5-SMP (y no en las plantillas)

Proyecto: `~/Documents/GitHub/Jos5-SMP` (Vite, puerto 4610; no es repo git, así que puede no
existir en otra máquina). Si existe, léelo antes de reimplementar cualquiera de estas piezas. Si no
existe, esta lista dice cómo estaban hechas.

| Pieza | Dónde | Cómo funciona |
|---|---|---|
| **Objeto que flota y se transforma** (manzana → cabeza de la skin; ítem por parada) | `objeto.ts`, `formas.ts`, `pixelart.ts`, `motor.ts` | Un solo `InstancedMesh`; cada forma es una lista de piezas (cubitos). Entre dos formas cada pieza sale disparada, gira y cae en su nuevo lugar, en ola de arriba abajo. `formaSprite` hace cubitos de un sprite de 16×16; `formaCabeza` hace losas desde una skin de 64×64. Va en una 4.ª capa del motor (su escena y cámara, tras `clearDepth`) y se coloca en px de la ventana midiendo "slots" del DOM (`.slot-hero`, `.slot-historia`). |
| **Brillo de encantamiento** | `objeto.ts` | Franjas moradas que recorren el objeto, en el material (`encantar`). |
| **Pantalla "Cargando terreno…"** en cada portal | `cargaDe(t)` en `mundo.ts`, `mostrarCarga` en `main.ts` | Entre ENTRA y SALE del viaje se muestra un overlay con barra y destino, y se esconde la interfaz. |
| **Escena con guion en una parada** (se termina el portal, llega un creeper, explota, se prende) | `obra.ts`, `creeper.ts`, `obraDelPortal` en `zonas.ts` | Avance `m` 0..1 de esa parada (`obraDe(t)`), con momentos en `MOMENTO`. Los bloques que cambian no van en la malla: se dibujan sueltos con `luzEn()` para que tengan la misma luz horneada. La explosión corre en tiempo real al cruzar su momento (un evento), lo demás depende del scroll. Esa parada tiene más `QUIETO` (0.6) y más `DURACION` (2.8). |
| **Final con fundido a negro** (jugador, dragón, rayos, orbes, logro) y créditos | `epilogo.ts`, `dragon.ts`, `jugador.ts`, `finalDe(t)` | Parada extra sin texto (`ULT`); `finalDe` da `ui` (esconder la interfaz), `d` (avance de la escena) y `negro`. |
| **Modelos con las UV del juego** | `modeloMC.ts` | Cajas con el reparto de textura de Minecraft; giro de 180° en x para pasar de coordenadas del juego a three.js. Medidas del dragón sacadas con `javap` del jar. |
| **Texturas reales de Minecraft** + selector "Clásicas/Nuevas" | `scripts/extraer-texturas.py`, `texturas.ts` (`cargarTexturasMC`, `cambiarPaqueteMC`) | Baja el `client.jar` y el `programmer_art.zip` de Mojang (sha1 verificado) a `.cache/`, copia solo lo usado a `public/mc/` (en `.gitignore`). El atlas pinta primero lo dibujado y encima lo del juego; cambiar de paquete repinta el atlas en vivo. |
| **Grabar video del recorrido** | `scripts/capturar-video.cjs` | Chrome sin ventana por CDP con reloj virtual (`performance.now`, `Date.now`, `requestAnimationFrame` controlados): mueve `__irA(t)` o `__irS(s)` cuadro por cuadro, sin tirones. `__irS` cubre la página completa (−1 hero, 0..FIN recorrido, FIN..FIN+1 hasta el pie). |
| **Notas tipo HUD** junto al objeto, barra de ítems, contador | `main.ts` (`PASOS[].notas`, `marcarItem`) | Datos por parada; algunas notas cambian con el scroll (obsidiana puesta 6/14). |

## Texturas del juego: cuándo sí

- Solo en sitios de fans de Minecraft (un servidor, una serie, un canal). Nunca en el sitio de un
  cliente que no sea de Minecraft: ahí van texturas propias pintadas en código o hechas a mano.
- No se suben a git ni se redistribuyen sueltas: se extraen en la máquina con el script.
- El pie de página lleva: "Proyecto de fans. No es un producto oficial de Minecraft. No está aprobado
  ni asociado con Mojang o Microsoft."
- En el modo recorrido (como Jos5-SMP) el atlas dibujado en código queda de respaldo si no se
  extrajeron. En el modo película son obligatorias: sin ellas la carga dice qué comando correr.
  Detalles (script, tintes, capas del aldeano, cómo sacar modelos): `entidades.md`.
