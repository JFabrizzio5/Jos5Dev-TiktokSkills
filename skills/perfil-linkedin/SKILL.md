---
name: perfil-linkedin
description: Renueva un perfil de LinkedIn para que venda - banner con la marca, foto, titular en español e inglés, «Acerca de», destacados, servicios y una publicación de estreno - a partir de lo que el perfil ya dice y sin inventar logros. Incluye el generador del banner y una simulación de lo que tapa la foto redonda. Úsala SIEMPRE que diga que su LinkedIn está soso, pida banner o portada de LinkedIn, mejorar el titular o el «Acerca de», qué poner en destacados, o preparar su perfil para conseguir clientes, aunque no diga "skill". Para la foto usa foto-perfil-cine.
---

# LinkedIn que vende sin inventar

El perfil lo lee un dueño de empresa con un problema, no un reclutador que cuenta tecnologías.

| Cuando vayas a… | Lee |
|---|---|
| escribir titular, «Acerca de» o publicación | [references/textos.md](references/textos.md) |

## Flujo

1. **Lee el perfil completo** con su sesión: «Acerca de», experiencia con fechas, servicios, última publicación. Solo leer.
2. **Anota contradicciones** (un puesto que ya terminó escrito en presente, cifras distintas en dos lugares) y pregúntalas.
3. **Banner** con `scripts/banner.py` y revisa la simulación.
4. **Textos** en un solo archivo, listos para copiar, con una lista de «revisa antes de pegarlo».
5. Enséñaselo. **Cambiar el perfil es otro paso y necesita su sí**: es público y avisa a sus contactos.

```bash
python3 scripts/banner.py datos.json banner.png --foto perfil.jpg --simula vista.png
```

## Banner

- Dos líneas: qué haces y para quién. Debajo, el cargo y el sitio. Nada de listas de tecnologías: a ese tamaño no se leen.
- La foto redonda tapa abajo a la izquierda. El texto empieza en 30 % del ancho.
- Si su cara ya sale en el círculo, no la repitas en el banner.
- Arriba a la derecha LinkedIn pone el botón de editar: no pongas ahí el logo.

## Reglas

- Cada logro sale de su perfil, su CV o su repositorio. Si no hay fuente, se pregunta.
- Los clientes van sin nombre, salvo que ya sean públicos o dé permiso.
- No prometas lo que la empresa no ofrece (soporte las 24 horas, por ejemplo).
- Un banner no arregla meses sin publicar. Díselo.
