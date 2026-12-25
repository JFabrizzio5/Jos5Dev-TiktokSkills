---
name: videos-avatar
description: Hace los videos explicativos verticales de @jos5dev con su avatar recortado (su foto cambia de pose y de lado), su voz real grabada con teleprompter o una voz de prueba, subtítulo renglón por renglón, escenas animadas en código y capturas de fuentes oficiales. Incluye grabadora local, montaje de tomas, medición de tiempos, armado del audio, piezas de Remotion y un ejemplo que corre solo. Úsala SIEMPRE que pida "otro video así con mi avatar", "explica cómo funciona X", "te enseño el backend de X", "arma el video" después de grabar, "pásame el teleprompter", "mejora mi voz", o poner un paper o captura de referencia en un explicativo, aunque no diga "skill". Para videos hablados a cámara usa edicion-tiktok; para animación sola sin avatar, motion-2d; para anuncios narrados, anuncios-cometax.
---

# Videos explicativos con avatar

Una foto recortada que se mueve con la voz, un problema por escena y objetos que hacen lo que él va diciendo. Duran de 60 segundos a 9 minutos.

| Cuando vayas a… | Lee |
|---|---|
| escribir el guion y escoger las fuentes | [references/guion.md](references/guion.md) |
| grabar, montar, animar y renderizar | [references/produccion.md](references/produccion.md) |
| partir de algo que ya funciona | [`proyecto/`](proyecto/): `src/Ejemplo.tsx` y `guiones/ejemplo.json` |

## Reglas que no se negocian

1. **Todo en un solo guion.** Si agrega ideas a media tarea, van dentro del guion en curso. No lo partas en varios videos si no lo pide.
2. **Que lo entienda alguien que no programa.** Cada tecnología entra después del problema que la pide y con una comparación de la vida diaria: el navegador es la
   ventanilla, el servidor la oficina de atrás, Redis un pizarrón.
3. **Cada parte dice cómo se revisa.** «Pícale dos veces a Pagar: tiene que salir un solo cobro.» Sello amarillo, siempre igual.
4. **Los subtítulos llevan lo que dijo, no lo que decía el guion.** Primero se transcribe la toma final; después se escriben los renglones.
5. **Toda referencia se ve.** Si menciona a la NASA, un informe o un paper, va la captura del documento oficial, con la parte marcada y la fuente escrita. Recortada
   para que se lea en un celular. Nada de Wikipedia.
6. **Las cifras son medidas o tienen fuente.** Si es prueba propia, la pantalla dice en qué equipo se hizo. Si es ejemplo, dice «ejemplo».
7. **Nada de vender en la voz.** La agencia va solo en la tarjeta de seguir y en la descripción. Se le habla al programador y al dueño de proyectos, no a «tu negocio».
8. **Su voz natural.** Limpia y pareja, sin bajarle el tono. Si hay que usar otra voz para una prueba, avísale antes.
9. **La cara completa y a buena distancia.** Cabeza de unos 640 px de alto, hombros normales, cambia de lado cada ~3 s en una pausa. Nunca pegada a la cámara.
10. **El cierre es él más la tarjeta.** «Recuerda seguirme y…» algo del tema; la tarjeta entra debajo de él y recibe un toque. No se corta a otra pantalla.
11. **Casos de clientes sin nombres, montos ni datos internos.**

## Orden de trabajo

1. Datos verificados → guion → su visto bueno. 2. Teleprompter y grabación. 3. Escoger tomas y limpiar la voz. 4. Transcribir y fijar renglones.
5. Escenas. 6. Un cuadro del final de **cada** escena, y corregir. 7. Render. 8. Revisar y mandárselo con la descripción. **No se publica sin su sí.**

Para empezar de cero:

```bash
cp -R ~/.claude/skills/videos-avatar/proyecto mi-video && cd mi-video && npm i && pip install -r requirements.txt
```

Necesita Node, Python 3, `ffmpeg` y `whisper-cli` con un modelo. El proyecto trae siluetas de muestra: cámbialas por fotos recortadas (ver producción).
En la computadora de Joseph el proyecto completo, con sus poses, es `Jos5dev-Presentacion` (`video/src/avatar/`, `grabadora/` y `herramientas/avatar-*.py`): ahí se trabaja, no en una copia.
