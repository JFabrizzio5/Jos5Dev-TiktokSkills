---
name: carruseles-tiktok
description: Hace carruseles de foto para TikTok/Instagram de @jos5dev (tecnología, roadmap, lenguajes, certificaciones, consultoría, motivacionales) con sus fotos reales y el estilo aprobado. Úsala SIEMPRE que pida un carrusel, unas diapositivas para TikTok o "otro como el del roadmap".
---

# Carruseles de TikTok de @jos5dev

Todo vive en `~/Documents/GitHub/carrusel-studio`. Lee su `README.md` (secciones de TikTok) antes de tocar código. Los carruseles terminados quedan en `entregables/tiktok-<nombre>/`, con un `pie-de-foto.txt`.

## Estilo aprobado (2026-11-07, después de 6 vueltas; no lo cambies sin que lo pida)

**Portada y cierre** se hacen con `tiktok_carrusel.py` y la entrada va en su `CARRUSELES`:
- Foto real de él, con filtro de color. Encima, una palabra gigante roja `#ff2d3d` en League Gothic con volumen, DETRÁS de él (recorte con la máscara de Vision).
- Arriba, una línea en Cormorant italic. Si el fondo es claro, sale oscura sola.
- Abajo, una frase de 8 palabras como máximo, en Avenir Bold de 60 px sobre una banda oscura redondeada.
- La palabra gigante va **solo en portada y cierre**. En todas las láminas se siente agresivo.
- Las reglas de portada del 16-nov (las que valen) están abajo, en «Qué funciona y para quién».
- La foto necesita aire sobre la cabeza (unos 450 px a 1920 de alto). Si no hay, usa `bajar` cuando sea pared lisa, o escoge otra foto.

**Láminas de en medio** se hacen con `tiktok_infografias.py` y la entrada va en su `CARRUSELES`. Estilo "terminal nocturna editorial":
- **Un visual protagonista grande por lámina**, distinto en cada una: logos flotantes con glow y reflejo (sin cuadro), terminal neón con marco HUD, número gigante, diagrama, checklist en HUD, post-it, cuadrícula, su recorte junto a pasos.
- **Etiqueta:** SF Mono roja (`JUNIOR · 01`).
- **Título:** de 2 a 4 palabras en Avenir Heavy de 124 px, con UNA palabra en rojo (`*así*`).
- **Remate:** en Cormorant italic de 68 px, 9 palabras como máximo, en minúsculas.
- **Máximo 25 palabras por lámina.** Lo demás va en `PIE_DE_FOTO`.
- **Número gigante opcional** en degradado rojo, a top 470, detrás del visual y no del título.
- **Fondo:** su foto de noche difuminada al 32 %, con viñeta y grano.

**Reglas del 2026-11-08:**
- **Máximo 2 terminales por carrusel.** Si no saben de qué hablas, la terminal los espanta. Lo demás, con imágenes y gráficas que se entiendan solas: `v_chat` (burbujas con la IA), `v_repo` (nodo hacia logos), `v_radial` (evento hacia avisos con emojis), `v_barras` (cascada de horas), `v_flujo` con `iconos`, logos flotantes y números grandes. Si alguien solo ve las imágenes, tiene que entender de qué hablas.
- **Analogías:** cada concepto técnico se explica con una analogía de la vida diaria que se dibuje con 2 o 3 emojis (por ejemplo, Repository es un mesero, Strategy un GPS, Adapter el adaptador de enchufe, Observer un canal, la inyección las pilas). El título es la analogía ("Es como un *mesero*") y el nombre técnico va solo como etiqueta al final (`etiqueta='Repository'` pone "En código se llama: …"). El nombre técnico nunca va en el título ni en la etiqueta roja de arriba: se siente raro.
- **Conceptos en series (patrones, herramientas):** antes de cada analogía va una lámina de presentación `v_presenta` (`nombre`, `emoji` de la analogía, `remate` = "cuando…", `sub` opcional). La etiqueta de arriba dice "PATRÓN 1 DE 5" y la de la analogía "REPOSITORY, FÁCIL". Así, al hacer scroll se sabe de qué hablas.
- **Íconos 3D en vez de emojis:** usa los PNG de Fluent Emoji (Microsoft, MIT) que están en `carrusel-studio/iconos3d/`; `icono('mesero', 120)` los pone y cualquier visual acepta el nombre en lugar del emoji. Para bajar otros: `https://cdn.jsdelivr.net/gh/microsoft/fluentui-emoji@main/assets/<Nombre>/3D/<nombre>_3d.png` (los que tienen tono de piel van en `/Default/3D/..._3d_default.png`).
- **Serie técnica = 3 láminas por concepto:** presentación (`v_presenta` con número en contorno, ícono 3D y nombre gigante) → analogía (íconos 3D) → código (`v_codigo`: editor con colores, pestaña con nombre de archivo, máximo unos 10 renglones de 38 caracteres a 35 px; una línea con `!!` sale marcada en rojo como el error). El editor no cuenta como terminal; terminales neón, máximo 2.
- **Índice al inicio** (`v_indice`, con número, ícono 3D y nombre) para que desde la lámina 2 se sepa qué vas a explicar.
- **Gancho:** pídele a ChatGPT 6 portadas MUY polémicas (que piquen sin insultar ni mentir) y usa la más fuerte. Ejemplo aprobado: "si solo vibecodeas, no eres / PROGRAMADOR / Eres quien le pide código a una IA".
- **Portada:** que genere cercanía e impacto, con su cara y su expresión bien visibles.
- **Zoom:** si la foto muestra mucho cuerpo o la panza, usa `zoom` y `fy` (campos 8.º y 9.º de la tupla, por ejemplo `None, 0, 1.4, 0.2`). Calcula `fy` para que la cabeza quede cerca de y≈620.
- **Cierre:** siempre lleva "Sígueme: @jos5dev". Si es para compartir, la palabra es COMPARTE ("mándaselo a tu compa que…"); si es para debatir, COMENTA. El pie de foto también pide comentar y compartir.

## Qué funciona y para quién (12–16 nov, manda sobre lo anterior)

- **Lo que más pega en el nicho** (revisé 221 carruseles con likes en la pestaña Foto de TikTok): **historias en diálogo
  junior ↔ senior**, una frase por lámina y una lección real (borrado lógico, preguntar a tiempo). Llegan a 50K–226K likes.
  Le siguen las fotos nativas con texto y tono de compa («No apliques a tu primer trabajo sin saber esto…»).
  **Lo que pierde:** infografías muy diseñadas y listas «junior vs senior» (≤ 2K). Para diálogos usa `v_dialogo`
  (junior = ícono 3D, senior = su cara) o `v_dialogo_dueno` (dueño ↔ él).
- **Público:** **enfócalo en programadores**, pero que sirva también a dueños de negocio («que el dueño usa y el programador
  instala»). La descripción abre hablándole a los dos.
- **Que no sea plano:** alterna el título arriba y abajo, y la inclinación izquierda/derecha. Después de cada repo o
  herramienta, enseña la app corriendo (`v_app`) o la tarjeta real del repo (`v_captura`).

**Portadas (16-nov, quinta vuelta, la que vale):**
- Su foto completa con su fondo real + frase arriba + palabra roja gigante **detrás de su cabeza** + banda abajo
  (`tiktok_carrusel.py`, como PELIGRO, NOVATO, ROADMAP, PROGRAMADOR, MESES).
- Alternativa que también aprobó: un **render 3D genérico** (Unsplash, licencia libre, fuente anotada en
  `material/genericas/FUENTES.txt`) a 9:16, con máscara de Vision para que la palabra quede detrás del objeto. Si el
  objeto es rojo, la palabra va arriba con `cy` fijo.
- **Nunca:** su recorte sobre fondo negro («culerísimo»), portadas HTML (`v_tapa*`, `v_portada`: `PORTADA_HTML = {}`),
  ni la misma plantilla en todos los carruseles: **cada uno con una portada distinta**.
- Si la cabeza queda muy arriba: `bajar` 220–280 (solo con pared lisa arriba; si no, sale una costura) o escoge otra foto.

**Cierres:** foto **de pecho para arriba** (nada de cuerpo completo de perfil: «¿me veo gordo?»), con aire arriba para
que se lea COMENTA/COMPARTE, y que no repita la foto de la portada. En las carpetas de fotos compartidas hay gente que **no
es él** (playera blanca, suéter gris): si dudas, pregúntale antes de usarla.

**NO le gusta:**
- cuadros blancos detrás de logos;
- tarjetas apiladas tipo PDF ("muy estructural");
- un recuadro rojo en cada título;
- oscurecer toda la foto;
- texto blanco sobre pared blanca;
- letra chica (piensa siempre en cómo se lee en el celular).

**Zona segura de TikTok:** deja libres unos 140 px a la derecha y unos 400 px abajo. Todo lo importante va entre y=200 y y=1500.

## Textos

- **Tono:** español de México, como si lo dijera a cámara con un amigo. Cercano y directo, sin frases de póster ni de LinkedIn, sin groserías.
- **Datos:** no inventes datos ni logros suyos. Un número de ejemplo se marca como "ejemplo".
- **Revisión con ChatGPT (él lo pide; dice que yo no humanizo):** abre https://chatgpt.com en el navegador integrado (funciona sin sesión), pega todos los textos con las reglas y aplica lo que cumpla los límites. Él se fija en que se haga. Si no se puede, usa un subagente redactor y díselo.
- **Opiniones:** las cosas debatibles ("los mejores…") se presentan como su opinión.

## Fotos

- **Fuente:** sus fotos llegan como HEIC a `~/Downloads`, muchas duplicadas con " 2". Quita duplicados con md5.
- **Convertir:** `sips -s format jpeg`. sips NO aplica la orientación, así que después hay que pasar por `ImageOps.exif_transpose`. En zsh, un glob sin coincidencias aborta el comando; usa `ls | grep -iE`.
- **Máscara:** `mascara.swift` (Vision). Compílala con `swiftc -O`. En fotos de laptop casi nunca encuentra sujeto, y está bien: ahí la palabra va en el cielo.
- **Filtro:** `filtro_retrato.py`, con la máscara, para todas sus selfies. **Nunca** las mejores con un modelo de imagen (ChatGPT o gpt-image), porque redibuja y le deforma la cara. Él pidió explícitamente solo color y filtros. Las ya filtradas están en `entregables/fotos-filtradas/`.
- **Recortes:** PNG con transparencia, hechos con la foto filtrada y la máscara. Se usan en láminas como "Mi método".
- **Fondos:** foto recortada a 9:16 → 540×960 → blur 7 → 1080×1920.
- **Videos:** si manda videos, revisa qué son antes de usarlos. Uno era un documental grabado de la tele.

## Flujo

1. Propón tema, portada (palabra gigante), 6 a 9 láminas de en medio (título, visual, remate) y cierre. Los temas que pidió: tecnologías, roadmap, lo que debe entregar una consultora, 7 lenguajes con futuro en IA, mi opinión, certificaciones.
2. Prepara en el scratchpad las fotos enderezadas, filtradas, las máscaras, los recortes y los fondos.
3. Agrega las entradas a los dos `CARRUSELES` y, si hace falta, un visual nuevo `v_*`. Reusa los que ya existen: `v_mapa`, `v_preguntas`, `v_medir`/`terminal()`, `v_simple`, `v_horas`/`numero_gigante()`, `v_firmar`/`v_checklist` (checklist; `marca="x"` pone taches), `v_logo_hero`, `v_term`, `v_numero`, `v_postit`, `v_flujo` (diagrama de 3 nodos: app → patrón → externo), `v_metodo`, `v_temporizador`, `v_commit`, `v_tres`, `v_direccion`, `v_grid`, `v_amanece`, `logo_flotante()`.
4. Corre `python3 tiktok_infografias.py <carrusel> <fondos> <recto> <masc> <recortes> entregables/tiktok-<carrusel>`. Usa Chrome headless; cada carrusel tarda unos 15 s.
5. **Revisa cada lámina con Read**, en una hoja de contacto y luego en tamaño real. Busca textos encimados, renglones partidos, el número detrás de una palabra roja y la persona tapando texto. Corrige antes de entregar.
6. Antes de regenerar, pasa la versión anterior a una subcarpeta `_vN-…` dentro de la carpeta del carrusel; no borres nada.
7. Entrega con SendUserFile (`display: render`) y deja el `pie-de-foto.txt`. Siempre recuérdale qué no está verificado (números de ejemplo, datos que no checaste en la doc oficial).
8. Publicarlo es otro paso y necesita su sí: sigue la skill `publicar-redes`. Los carruseles van en el patrón video, video, carrusel.

## Logos

Vienen de devicon (MIT) y están en `logos/`. Bájalos con `curl` de `https://cdn.jsdelivr.net/gh/devicons/devicon@v2.16.0/icons/<n>/<n>-original.svg`. Los que son negros (github, rust, aws-wordmark) llevan `invertir=True` en `logo_flotante` para que se vean sobre el fondo oscuro.

## Material fijo y envío al iPhone (2026-11-09)

- Fondos, máscaras y recortes ya procesados están en `carrusel-studio/material/` (no en el scratchpad: macOS limpia /private/tmp). Portadas y cierres usan `entregables/fotos-filtradas/`. Foto nueva: procésala y cópiala también a `material/`.
- Para mandarlos: http://localhost:4590/carruseles (preview `jos5dev-plan`). El orden por día vive en `Jos5dev-Presentacion/plan-local/carruseles.json`; agrega ahí cada carrusel nuevo con fecha y «porqué». El botón «Enviar por AirDrop» abre la ventana de AirDrop del Mac.
- **AirDrop:** manda **solo las imágenes**. Si van con un `.txt`, el iPhone guarda todo en Archivos y no en Fotos. La descripción va en el chat y en el portapapeles (`pbcopy`); si va como archivo, en UTF-8 **con BOM** (`utf-8-sig`), o le llegan los acentos rotos.
- **Datos técnicos:** lo que enseñe una herramienta (comandos, atajos) se comprueba en la documentación oficial antes de ponerlo. El atajo `#` de memoria de Claude Code ya no existe: no lo uses.
