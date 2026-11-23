---
name: publicar-redes
description: Cómo publicar el contenido de @jos5dev en TikTok, Instagram, Facebook y YouTube Shorts - su visto bueno antes de todo, 1 al día, HDR, ubicación, cuenta correcta, promociones segmentadas, límites de subida y trampas de cada plataforma. Úsala SIEMPRE que pida publicar, subir, programar o promocionar un video o carrusel, mandarle una vista previa, "súbelo a IG/Facebook/YouTube", o armar el calendario de publicaciones.
---

# Publicar el contenido de @jos5dev

Todo se publica desde **su Chrome** (Claude in Chrome), con sus sesiones. El estado de qué salió y cuándo vive en
`~/Documents/GitHub/Jos5dev-Presentacion/plan-local/` (`publicaciones-diarias.json`, `estrategia.json`,
`estrategia-marcas.json`, `youtube-plan.json`, `carruseles.json`). **Léelos antes de proponer qué sigue.**

## Reglas que no se rompen

1. **Nada se publica sin su sí explícito**, en ninguna red. Primero le enseñas la vista previa y esperas. Un cron o tarea
   programada tampoco publica solo.
2. **Máximo 1 publicación al día en TikTok**, con el patrón **video, video, carrusel** («para que nos duren»).
3. **Comprueba que no esté ya subido**: historial, `estrategia.json`, su perfil y la cola de YouTube (ahí hay descartados
   ya programados).
4. **Jamás en X.** Ni publicar ni abrir el compositor. No uses el menú «Compartir» de TikTok para explorar: sus íconos abren
   otras redes al primer clic. Si se abre una pestaña de X por error, ciérrala sin tocar nada y avísale.
5. **Nunca pagues.** En promociones dejas todo listo y **él** escribe los datos de pago. Antes, confirma con él monto,
   duración y total.

## Vista previa

- **En el chat con SendUserFile**, no por AirDrop. Si el archivo pesa más de ~30 MiB o él está fuera, no le llega bien al
  celular: usa la página de vista previa en **su** VPS (detalles en la memoria; nunca en el servidor de Rankit ni de un
  cliente). Haz una copia ligera HEVC HLG y bórrala de ahí cuando se publique.
- Junto con la vista previa: la descripción propuesta, en qué redes, día y hora.

## El archivo

- **Siempre en HDR**, no «HD»: `python3 herramientas/hdr-hlg.py <entrada> <salida>` (o `hdr-real.py` desde el crudo del
  iPhone). Comprueba con ffprobe que diga `color_transfer=arib-std-b67`. Sube ese archivo.
- **Descripción:** arranca con la frase exacta que la gente busca (Search Insights) y la misma frase se dice en el primer
  segundo del video. Termina pidiendo comentar o compartir y con «Sígueme para más».
- **Sonido:** para poder promocionar en TikTok tiene que ser original o de la Biblioteca de Música Comercial. En Instagram,
  un reel con música con licencia no se puede impulsar.

## TikTok (TikTok Studio, cuenta @jos5dev)

- **Ubicación:** «Ciudad de México · México», en el formulario de subida (también se puede editar después). No inventes otra.
- **Promocionar** existe en la web: botón «Promocionar publicación» o tiktok.com/promote/web/main.
  - Nunca con «Audiencia global». Usa el público guardado **«Programadores MX»** (México, 18–34, intereses de educación
    superior, formación en TI y computadoras) u otro de su nicho.
  - Objetivo: seguidores o visitas al perfil, no vistas. Lo medido: las promos globales dieron ~$38 por seguidor y un
    público que no es el suyo.
  - Solo promociona un video si en sus **primeras 3 h orgánicas** pasa de ~430 vistas y ~10 s de promedio.
  - El teclado del presupuesto pierde clics: borra de uno en uno y verifica el número.

## Instagram y Facebook

- **Cambia de cuenta antes de publicar.** Instagram abre en su cuenta personal: cambia a **jos5dev** (está en «Cambiar»).
  Facebook abre en su perfil: «Switch» a la página **Jos5Dev**. Si el editor dice «Friends · Your Facebook friends», estás en el
  perfil personal: descarta y cambia. Al terminar, regresa a su perfil personal.
- **Límite de 10 MB del `file_upload` de la extensión:** parte el archivo con `split -b 9000000`, sube las partes a un input
  inyectado de una en una, únelas con `new File([...])`, comprueba tamaño + sha256 y mételo al input real con DataTransfer +
  `change`. Facebook bloquea fetch a localhost (CSP), así que ahí no sirve el truco de YouTube.
- **Instagram:** proporción «Original»; «Compartir en Facebook» apagado.
- **Facebook:** reel en facebook.com/reels/create/. Después de «Post» pueden salir «Speak with people directly» («Not now») o
  «Hosting an event?» («Publish Original Post»): **no navegues hasta que termine** o se pierde. Revisa que diga «Publish now» y no
  «Scheduling options». Escribe el texto con teclado real línea por línea (`insertText` pierde los saltos). No uses Escape
  para cerrar sugerencias: cierra el diálogo.
- Ubicación «Mexico City» en las dos.

## YouTube Shorts (canal @Jos5Dev)

- Studio abre otro canal por defecto: cambia en youtube.com/account («All channels» → Jos5Dev) y luego abre Studio.
- **10 subidas por 24 h, en ventana móvil.** Una tanda nueva tiene que empezar después de la hora en que terminó la anterior.
  Subir más pide verificación avanzada: eso lo hace él.
- Subida sin arrastrar: `plan-local/servidor.py` sirve los mp4 solo al origen de Studio y `plan-local/youtube-subir.js`
  (se pega entero en la pestaña) llena el formulario y programa. La **fecha** se escribe con teclado real.
- Un video que espera corte no se sube: en YouTube no se cambia el archivo después.
- No cierres la pestaña de Studio hasta que terminen las subidas.

## LinkedIn

Versión sin teaser de cada pieza (`-li`), martes y jueves temprano. Para editar su perfil, mira la memoria de
automatizar LinkedIn: sin emular viewport y verificando con `find`/`read_page`, no con la captura.

## Al terminar

- Marca lo publicado en el JSON que corresponda y anota el enlace.
- Dile qué salió, en qué red y qué no pudiste confirmar (por ejemplo, si la red conservó el HDR).
- Para medir cómo le fue, usa la skill `metricas-tiktok`.
