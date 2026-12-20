---
name: readme-github-animado
description: README de perfil o de proyecto en GitHub con animaciones que sí corren ahí (SVG con CSS y webp animado) - portada con la persona y palabras gigantes detrás, tecnologías que pasan de 2D a 3D, productos en laptop y celular 3D, edificio de servicios que se arma piso por piso, sistema isométrico que aguanta fallas, framework que se construye con sus comandos, carrusel 3D de insignias, terminal que se escribe sola y videos reales en miniatura. Úsala SIEMPRE que pida mejorar el README, "que se vea cabrón mi GitHub", "que tenga animaciones", poner sus videos, productos, certificaciones o tecnologías en GitHub, o un banner animado para un repositorio, aunque no diga "skill". Para páginas web con scroll usa scroll-cinematico; para videos, motion-2d o motion-2d-3d.
---

# README de GitHub que se mueve

Nació al rehacer el perfil de @JFabrizzio5 (20-dic-2026). Todo se genera con código desde un JSON, así que cambiar un dato es volver
a correr un script.

| Cuando vayas a… | Lee |
|---|---|
| escoger piezas y escribir los textos | este archivo |
| entender qué deja y qué no deja GitHub | [references/limites-github.md](references/limites-github.md) |
| construir o corregir una pieza 3D en SVG | [references/svg-3d.md](references/svg-3d.md) |

## Piezas

| Script | Qué hace | Entrada |
|---|---|---|
| `portada.py` | Palabras gigantes que suben por detrás de la persona, con un cometa en cada cambio | foto recortada y fondo |
| `gancho.py` | La persona viendo una frase grande y preguntas que cambian, con «?» en volumen | foto recortada viendo a la izquierda |
| `dos_a_tres.py` | 15 logos planos que giran a isométrico y se levantan en tres grupos | logos SVG y tres grupos |
| `producto3d.py` | Web real plana → laptop 3D con la página desplazándose → sale el celular | capturas de página completa |
| `torre.py` | Edificio que se construye: cada piso es un servicio | de 4 a 6 servicios |
| `sistema.py` | Maqueta: un servidor se cae y la cola le pasa el pedido a otro | nada |
| `arma_proyecto.py` | Se escriben los comandos y el proyecto se arma en bloques con su logo en volumen | comandos y logo |
| `carrusel3d.py` | Anillo de insignias que gira | de 4 a 7 imágenes |
| `terminal.py`, `banda.py` | Terminal que se escribe sola; banda de logos | texto; logos |
| `clip.sh` | Vista previa de un video vertical con la marca de la red | video y segundo |

`svgkit.py` trae lo común: texto a trazos, imágenes incrustadas, bloques isométricos. Requiere `pip3 install pillow fonttools numpy`,
`ffmpeg` y `webp`. Las fuentes por defecto son de macOS; en otro sistema, pasa las tuyas.

## Orden que funcionó

1. Portada con quién es y qué hace. 2. Su empresa y qué ofrece. 3. Productos. 4. Tecnologías. 5. Videos. 6. Cómo piensa un sistema.
7. Dónde lo aplicó, con resultados. 8. Código abierto. 9. Certificaciones con enlace. 10. Una invitación concreta a escribirle.

## Reglas

- **Una idea por pieza.** Si alguien que no programa no entiende la animación sin leer, falta contexto.
- **Variedad.** No repitas la misma coreografía: si ya hay un edificio, lo que sigue es una laptop o un anillo.
- **Nada inventado.** Cifras, clientes y premios salen de una fuente suya. Los comandos se copian del README del proyecto. Las insignias
  son las oficiales y cada una lleva su enlace para comprobarla.
- **Cuadrícula de videos:** por fila, uno de Facebook, uno de Instagram y uno de sus productos. Gana el mejor producido, no el más nuevo.
  Comprueba que el enlace abre **ese** video.
- **Nada de hype** («100 % uptime», «mentalidad sin límites»). Se escribe qué resolvió.
- **Precios fuera de las animaciones:** caducan. En `producto3d.py` se saltan con `tramos`.
- **Puestos con fechas.** Antes de poner un trabajo como actual, revisa su LinkedIn.

## Flujo

1. Lee el README actual y comprueba cada enlace. 2. Genera las piezas en `assets/`. 3. Revísalas con `cuadros.mjs` en varios segundos:
busca letras tapadas, cosas que se salen y huecos vacíos. 4. Arma la vista previa con `vista.sh` (claro, oscuro y a 390 px de ancho).
5. Enséñale un video de la vista previa **antes** de subir: un perfil es público. 6. Con su sí, commits por pieza. 7. Abre el perfil ya
publicado y confirma que cada imagen carga.

Commits: uno por cambio real y con mensaje que diga qué cambió. Sin commits vacíos ni fechas movidas para inflar la gráfica.
