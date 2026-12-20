# Qué deja y qué no deja GitHub

- **JavaScript: no.** Ni en el README ni dentro del SVG. Todo movimiento va con `@keyframes` de CSS dentro del archivo.
- **SVG como `<img>`:** no baja nada de fuera. Fuentes, fotos y logos van incrustados. La letra se convierte a trazos
  (`svgkit.texto`): se ve igual en todas las computadoras y no carga tipografías.
- **Estilos en el README:** se borran. Solo quedan atributos como `width`, `align` y `valign`. Para acomodar cosas lado a lado, una
  tabla con `width="33%"`.
- **Videos:** un `<video>` con un archivo del repo no se reproduce. Webp animado sí, y pesa bastante menos que un GIF.
- **Enlaces dentro de un SVG:** no funcionan. El `<a>` va en el README, alrededor de la imagen. Si una pieza necesita dos enlaces, son dos
  imágenes.
- **Rutas:** relativas (`assets/portada.svg`). Una ruta a otra rama se rompe el día que esa rama se borra.
- **Caché:** GitHub tarda unos minutos en mostrar una imagen que cambió con el mismo nombre.
- **Claro y oscuro:** cada pieza trae su propio fondo con orillas redondas, así se ve bien en los dos.

## Peso

| Pieza | Tope cómodo |
|---|---|
| SVG con fotos incrustadas | 500 KB |
| Clip de 4 s a 420 px y 15 cuadros | 400 KB a 1.2 MB |
| README completo | unos 8 MB |

## Trampas que ya mordieron

- Dos SVG de logos pegados en el mismo archivo chocan en los `id` de sus degradados y salen negros. Cada logo va como `<image>` aparte.
- El primer cuadro tiene que decir algo: es lo que se ve mientras carga y lo que queda con «menos movimiento». Se logra con retrasos
  negativos (`animation-delay:-0.9s`) o dejando el estado final como estilo base.
- Si dos palabras se turnan, la entrada de una se encima con la salida de la otra. Sin eso queda un instante vacío que parece error.
- Los SVG fuera de la pantalla se pausan. Es normal que una terminal empiece desde cero al llegar con el scroll.
- En una captura de página completa salen animaciones a medias. Para revisar, usa `cuadros.mjs`.
