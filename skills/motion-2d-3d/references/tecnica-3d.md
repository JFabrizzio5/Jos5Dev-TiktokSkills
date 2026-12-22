# Técnica 3D

## Por qué se ve bien

`motor.js` no usa trazado de rayos: cada cuadro es el **promedio de N pasadas** en las que la luz principal, la luz del cielo, el lente, el
subpíxel y el tiempo se mueven un poco. De ahí salen las sombras suaves, la oclusión, la profundidad de campo y el desenfoque de movimiento.
Corre en la GPU con `chrome-headless-shell`. A 1080×1920: ~0.27 s por cuadro con 64 pasadas y 0.37 s con 96 (Mac M5). Para fotos de prueba, 24–32.

## Contrato de una escena

```js
export function reloj({t: TT, dur}) {            // TT = tiempos.json de la pieza
  const t = voz(TT), V = t.V, fin = t.fin;       // V[i] inicio de frase; t.p(i, 'palabra', vez) segundo exacto
  return {scene, camera, foco, centro, radio,    // centro y radio: zona que cubre la sombra
    apertura, penumbra, sol, estudio, ambiente, dur,
    luces: (s) => ({clave, domo, cClave, cDomo}),
    plano: (s) => 0..1,                          // 1 = ilustración 2D, 0 = 3D
    update(s) {…},                               // se llama N veces por cuadro: función pura del tiempo, sin acumular estado
    post: (s) => ({ex, brillo, vineta, umbral})};
}
```
Se registra en `pagina.js` con el mismo id que la voz.

## El paso de 2D a 3D

- `plano(s)` mezcla color puro con luz completa. `orbita(camera, {tgt, az, el, dist}, k)` pasa de telefoto (k = 1) a lente normal (k = 0)
  conservando el tamaño: las dos cosas juntas son el truco.
- **La cámara empieza un poco antes que la luz** (0.2 s) y las dos tardan ~1.5 s. Al regresar, al revés.
- Objetos acostados (reloj, mapa, servilleta): lo plano es la vista desde arriba, `el = π/2`. Objetos de pie (cohete, bóveda): de frente, `el = 0`.
- El regreso a plano termina **antes** de `fin`; `salida(s, fin)` encoge, gira y apaga donde nace el logo.
- `material.userData.kPlano` corrige el brillo de un material en modo plano (pantallas ~1.5).

## Materiales y luz

- **Color de cada cosa, sobre fondo oscuro.** El color va en el material y en las texturas (`lienzo`), no en un filtro encima. Fondo y niebla azul noche o negro, y luces
  casi neutras para que no tiñan. En `post`, `sat` cerca de 1.1; quita `sobrio: true`, que hace gris el reflejo del estudio. Ejemplos: `video/tresd/*-color.js`.
- `barro(color)` para lo general; esmalte (`MeshPhysicalMaterial`, roughness .24, clearcoat 1) en violeta para lo que resuelve CometaX; metal solo en
  detalles. Luz clave ~2.6 cálida, domo ~1.75 frío, ambiente ~.5. Si se lava el violeta, baja la emisión, no subas el brillo.
- Cámara baja: fondo y niebla del mismo color que el piso iluminado; si no, aparece una franja en el horizonte. La niebla se mide desde la
  cámara: súmale el `dist` extra del telefoto.
- Noche: baja `luces` y sube luces puntuales cálidas; regresa al día cuando llega la solución.

## Piezas listas

`placa` (forma extruida con bisel y huecos), `caja`, `logo3d`/`logo2d`, `lienzo` (textura dibujada con Inter), `nubeGeo`, `engrane` en
`reloj.js` con la fórmula para que los dientes embonen, edificios y etiquetas en `mesa3d.js`, trazo de tinta que se dibuja en `servilleta.js`,
bóveda y papelito en `llaves.js`.

## Lo que ya mordió

- `t.p(i, 'no')` busca por **inicio de palabra**: «no» encuentra primero «Nosotros», y «un» encuentra «una». Usa el tercer argumento (vez).
- Cambiar el color de una luz con un `if` (día a noche) deja un salto en un solo cuadro: se funde con `lerp`. Para corregirlo basta rehacer ese tramo (`--a --b`) y empalmar.
- Espera a que termine el clip antes de empaquetar; si no, el paquete copia un mp4 a medias.
- Un nombre de componente repetido en `Plano2D.tsx` rompe el paquete completo. No edites fuentes mientras `terminar3d.sh` empaqueta.
- Las esperas con `pgrep` llevan `^node`; si no, dos videos en cola se quedan esperándose entre sí.
- Etiquetas junto a una luz puntual se lavan: más emisión y color base oscuro.

- Dos huecos que se cruzan en una `placa` borran los dos.
- Texto en la tapa de un cilindro sale girado 90°: `rotation.y = Math.PI / 2`.
- Con un objeto ya girado en X, para que gire de frente se usa su eje Y local.
- Una etiqueta que mira a la cámara: `quaternion.copy(camera.quaternion)` **después** de mover la cámara.
- Lo que cae con `cae()` arranca lento: súbelo mucho (16–22 unidades) para que no se quede flotando sobre el título.
- Varios mundos: las uniones 2D van al cuadro exacto (`Math.round(x * 60) / 60`) o se cuela un parpadeo.
