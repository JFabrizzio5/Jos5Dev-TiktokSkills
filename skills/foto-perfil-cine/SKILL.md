---
name: foto-perfil-cine
description: Convierte una foto real suya en un retrato de perfil con luz de cine - fondo oscuro, filo de color de la marca, ropa más negra o con saco - usando ChatGPT para la luz y regresando el detalle real de su cara desde la foto original. Deja también el recorte listo para ponerlo en portadas y banners. Úsala SIEMPRE que pida mejorar su foto, "ponme con mejor luz", "ponme saco", "hazme la playera más negra", foto para LinkedIn o GitHub, quitar un micrófono o un objeto de la foto, o meterlo en otra escena, aunque no diga "skill". Para portadas de carrusel usa carruseles-tiktok.
---

# Retrato con luz de cine, con su cara de verdad

Regla principal: **la IA cambia la luz, no a la persona.** No se toca la cara, la expresión ni el cuerpo.

Solo con fotos de quien lo pide y que sea adulto. No pone a nadie donde no estuvo, ni junto a gente con la que no estaba.

## Flujo

1. **Escoge la foto.** Posada, de pecho para arriba y con luz de un solo lado. Busca el original en tamaño completo: suele haber una copia
   chica en el chat y la buena en HEIC. Conviértela con `sips` y endereza con `ImageOps.exif_transpose`.
2. **Pide la edición** con el texto de [references/pedidos.md](references/pedidos.md). Pide pocas cosas por vez.
3. **Compara** original y resultado lado a lado, con un acercamiento a la cara.
4. **Regresa la cara real** con `cara_real.py`. Si dice que el parecido es menor a 0.4, la imagen no sirve: vuelve a pedirla.
5. **Ajusta la ropa** con `oscurecer_ropa.py` si la quiere más negra. Es más rápido y más fiel que volver a pedirla.
6. **Recorta** con `mascara.swift` (Vision) y `recorte.py`.
7. **Enséñasela** y pregunta si se ve como él. Deja las dos versiones si dudaba entre ropa suya y saco.

```bash
python3 scripts/cara_real.py original.jpg chatgpt.png a.png --zona "0.36,0.40 0.53,0.41 0.56,0.54 0.47,0.60 0.40,0.50"
python3 scripts/oscurecer_ropa.py a.png b.png --ropa "0.2,0.6 0.8,0.6 1,1 0,1" --cuida "0.4,0.63 0.6,0.63 0.6,0.75 0.4,0.75"
swiftc -O scripts/mascara.swift -o mascara && ./mascara b.png m.png
python3 scripts/recorte.py b.png m.png persona.png --mascara-original original-m.png
```

Las zonas van en fracciones de la imagen: `0.5,0.5` es el centro.

## Lo que ya mordió

- **Halo claro junto a la barba:** la zona de `cara_real.py` tocaba la orilla de la cara. Redúcela: ojos, nariz y boca bastan.
- **La manga desaparece sobre fondo negro:** Vision no distingue negro sobre negro. Pasa `--mascara-original` con la máscara de la foto
  de día.
- **Los brazos se cortan en línea recta** cuando la foto terminaba ahí. `recorte.py` los desvanece; sube `--lados` si aún se nota.
- **Descargar de ChatGPT la imagen equivocada:** la primera de la página es la que subiste. La generada dice «Imagen generada».
- **Fondo morado de más:** el color de la marca va como filo, no como baño.
- En un círculo de perfil la cara mide unos 60 px. Si los lentes o las manos tapan los ojos, avísale: tiene actitud, pero se reconoce menos.
