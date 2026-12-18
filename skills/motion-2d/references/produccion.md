# Producción

Todo vive en `Jos5dev-Presentacion` (Remotion, 1080×1920, 60 cuadros por segundo).

- `video/src/cine/D2Base.tsx`: curvas, `ap` (0→1), `Linea` (texto por letras), `Obj` (objeto con `giro` y `vuelta`), `Cierre`, `Lienzo`.
- `video/src/cine/D2<Nombre>.tsx`: una pieza por archivo; se registra en `PLANOS` (`Plano2D.tsx`) y en `Root.tsx`.
- `anuncios/cine/d2/<id>.py`: duración, voz y golpes. `herramientas/verbos-armar.py <id>` hace el audio y el JSON.
- `herramientas/d2-ver.sh <id> "0.5,1.2,…"`: arma, revisa tipos y saca la hoja de cuadros en `/tmp/d2-<id>.jpg`.
- Render: paquete y `herramientas/cine-render.sh`, uno a la vez.

## Objetos

1. Busca fotos de uso libre del objeto, de frente o cenital. Recorta con Vision de macOS.
2. Junta cuatro en una hoja de referencia y pide en ChatGPT **los mismos objetos** con un solo tratamiento: fondo transparente, cuadrícula 2×2 con espacio,
   de frente, fotografía de producto, sin manos, marcas ni sombra. Así salen de la misma familia.
3. `objetos-cortar.py hoja.png a b c d` los separa a `cine-public/obj/`.
4. Celular de frente: pantalla negra y lisa; la interfaz va debajo y el marco encima en modo *pantalla*.
5. Los emojis de Apple salen directo con su tipografía; hasta ~160 px se ven nítidos.

## Sonido

Golpes, bajo, aire y clacs se sintetizan en `verbos-armar.py`: no hay licencias. Claves: `k`/`K` golpe, `t` toque, `l` clac, `b` bote, `w`/`W` aire, `n` nota, `a` acorde,
`c` caída. Con voz queda en −14 LUFS; sin voz, −17 está bien. Voz: una sola generación con todas las líneas y `partir-voz.py`; revisa la licencia del plan antes de pautar.

## Lo que ya mordió

- **Letras que desaparecen:** el degradado recortado al texto falla en letras sueltas que rotan. Usa color sólido en todo texto que gira.
- **Nada de azar:** posiciones calculadas; cada cuadro se renderiza por separado.
- Física creíble: caída acelerada, rebote corto y **pivote en la esquina** (dominós), no giro por el centro.

## Lista antes de renderizar

1. ¿Se entiende sin sonido? ¿Cada palabra coincide con lo que se oye y se ve en ese segundo?
2. Textos a más de 90 px de la orilla; nada encimado cuando la palabra ya está quieta.
3. Ningún cuadro vacío por más de 0.3 s, salvo el silencio a propósito.
4. La coreografía no se parece a ninguna de la tabla.
5. Después del render: transcripción contra el guion, volumen y hoja de cuadros del mp4.
