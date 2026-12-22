# Generar: modelo, costo y pedido

## Modelos

| Modelo | Para qué | Costo (22-dic-2026) | Ojo |
|---|---|---|---|
| **`kling_4_5_preview` a 1080p** | **La primera opción para animar una imagen:** física, fuego, agua, cosas que truenan y caras que reaccionan | 2.5 por segundo (3 s = 7.5). Borrador a 480p: 1 por segundo | Seis de seis salieron a la primera. Acepta imagen de inicio y de final |
| `kling_video_edit --mode pro` | Editar una toma real: conserva cara, tiempos y cámara | 2 créditos por segundo (3 s = 6, 6 s = 12) | Tarda unos 3 min por 3 s |
| `kling3_0 --mode pro` | Animar una imagen, con o sin imagen final | 8.75 por 5 s (`std`: 7.5) | Pon `--sound off` |
| Seedance 2.5 `omni_reference` | Tomas con cámara compleja a partir de una foto real suya | 35 por 5 s a 720p, 80 a 1080p (oct-2026) | Bocetar a 720p |

- La cotización sale con `higgsfield generate cost …`, que no cobra, aunque sí sube los archivos. Con Kling coincidió exacto; en un lote con
  Seedance el cobro real fue ~40 % mayor. Deja margen cuando prometas un total.
- `higgsfield generate list` también trae trabajos de otras sesiones suyas: no los cuentes como tuyos.
- Si un intento falla con 503, revisa esa lista antes de repetir. Los scripts reintentan solo mientras no exista el trabajo, para no pagar dos veces.
- Una toma que él ya generó se baja con `higgsfield generate get <id> --json` → `result_url`. No la generes otra vez.

### Kling 4.5: lo que se aprendió (22-dic-2026)

- **El logo sí aguanta si ya viene en la imagen de inicio,** estampado con los pliegues y la luz del objeto. En el paracaídas quedó idéntico los 73 cuadros. En algo rígido que se va de cuadro, como el cohete,
  se pintó después siguiéndolo.
- **Lo chico y repetido se deshace** (papeles, confeti). Bórralo de la imagen y ponlo en código sobre la toma.
- Con caras, primero el borrador; con objetos, directo.
- El pedido y el salto de 3D a real están en la skill `historias-de-cine`.

## La referencia, en su ChatGPT

En su Chrome, con su sesión, en chatgpt.com/images. Sube cuadros reales y di cuál es cuál. El pedido que funciona tiene tres partes:

1. **Qué foto se edita y para qué son las otras:** «Te paso dos fotos del mismo hombre. Edita la PRIMERA… la segunda es solo para…».
2. **Los cambios, contados:** «cambia solo dos cosas. Uno… Dos…».
3. **Todo lo que queda idéntico,** con nombre: cara, lunares, cabello, barba, complexión, postura, manos, cadena, reloj, encuadre, luz. Si es él: «no me
   adelgaces, no me cambies la cara».

Cierra con «tiene que parecer foto de celular sin retocar, no un render: reflejos reales, algo de polvo, mismo ruido». Vertical 9:16.

- **De perfil completo la IA le afina la cara** e inventa la nariz. Usa el giro de tres cuartos de una foto real.
- **Interiores y carros reales:** pasa fotos con licencia del modelo que quieres imitar y pide «sin escudo». Descrito solo con palabras sale de videojuego.
- **Un lugar concreto:** tres vistas reales como guía y «crea una fotografía nueva y original», sin letreros. Las de Street View no pueden salir en un anuncio
  ([reglas de Google](https://about.google/brand-resource-center/products-and-services/geo-guidelines/)): solo sirven para conocer el lugar. Para un recorrido haz también el cuadro de tres
  segundos después: «mismo video, el coche avanzó 25 metros».
- Al descargar, **abre el archivo y confirma que es el tuyo**: la primera imagen de la página es la que subiste, y puede haber otra descarga suya al mismo tiempo.

## El pedido a Kling

En inglés, y en este orden: qué se conserva, qué cambia (numerado), qué hace cada imagen y qué no debe salir.

**Editar una toma real**

```
Edit this real phone video. Keep the whole action exactly as it is: [acción por partes, en orden], with exactly the same timing in every frame.
Never show him [resultado final] before he does it in the video. Only change two things.
First: replace [lo viejo] with [lo nuevo] of reference image 1: [formas concretas]. Second: [ropa u objeto] of reference image 2, with natural folds that
follow his movement. Image 3 is his face: keep his exact face, hair and beard, and take his body, posture and movement only from the video. Do not slim him
down, do not restyle him. Keep the camera movement, [piso, techo, cielo, luz] exactly as they are. Real phone footage, not a render. No car logos, no text.
```

**Estudio negro con el logo atrás**

```
Edit this real video so that it looks like reference image 1. Replace ONLY [fondo y mesa] with the pure black studio of image 1: a completely black wall with
the large glowing white symbol behind him, exactly the same shape, size and position, fixed to the wall and partly hidden by his head and shoulders, and a
polished black desk with soft reflections. Clean white and faint violet rim light on hair and shoulders. […] Both glowing symbols stay sharp, stable and
undistorted in every frame. No apple logo anywhere, no text, no other lights.
```

**Calle por la ventana, con inicio y final**

```
Real footage filmed from the side window of a car that drives straight forward along an avenue at constant city speed. The camera never turns, zooms or stops.
The whole street slides smoothly from right to left with natural parallax: [lo cercano] goes by fast with motion blur, [lo lejano] moves slower. The buildings
are exactly the ones in the first and last frame: […]. Constant speed from the first frame to the last, no slow start, no slow end. No people, no signs, no
text, no logos, no new buildings.
```

## Lo que salió mal y cómo se evita

| Falla | Causa | Arreglo |
|---|---|---|
| Aparece ya de pie, sin bajar del carro | Al inicio estaba tapado y copió la pose de la referencia | Empieza el recorte cuando ya se ve; manda la referencia **sin él de cuerpo completo**: solo el carro, la luz y su cara |
| Los zapatos regresan a su color al final | La IA vuelve a lo que ve en el video | Corrige el color en la **toma de entrada**, no solo en el pedido |
| El logo sale como una «O» o tiembla | No sabe dibujar marcas | Pide el lugar vacío y pon el real por código (`arreglar-tomas-video`) |
| Letrero al revés | La toma va en espejo | Bórralo en código; revisa también números y matrículas |
| Se inventa la calle | Solo tenía la imagen de inicio | Imagen de inicio **y** de final |
| El velocímetro marca 0 con el carro andando | La IA no entiende el dato | `texto_en_pantalla.py`, en la perspectiva de la pantalla |
| Carro de caricatura | Pedido genérico («futurista, de lujo») | Fotos de un carro que existe, «ningún render», con polvo y uso normal |
| Más delgado o con otra cara | Referencia de cuerpo o perfil inventado | «Take his body only from the video», y mide hombros contra cabeza |
