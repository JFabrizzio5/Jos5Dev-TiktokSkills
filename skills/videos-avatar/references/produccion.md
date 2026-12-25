# Producción

Todos los comandos se corren desde la carpeta del proyecto.

## 1. Grabar

`python herramientas/grabadora.py` abre un teleprompter en http://localhost:4720 (solo en esa computadora). Primero **Prueba**: mide ruido, saturación, zumbido y eco.
Luego **Teleprompter**: espacio pasa de frase, `R` marca una repetición. Las tomas quedan en `voz/tomas/`, en WAV sin compresión.

- Micrófono a 10–15 cm y un poco de lado. Si se satura, baja la ganancia: lo saturado se disimula, no se recupera.
- Sin cancelación de ruido ni volumen automático del navegador: la página ya los apaga.

## 2. Escoger tomas

Transcribe la toma completa con tiempos y anota de qué segundo a qué segundo va la **mejor** versión de cada frase. Casi siempre es la última repetición.

```bash
python herramientas/monta.py <id> voz/tomas/<toma>.wav 0-5.3 5.5-16.8 246.6-250+262-270.2
```

Uno por frase, en orden; `+` une dos pedazos. Corta silencios, aprieta pausas y limpia la voz (`voz-real.py`: recupera picos, quita retumbe y ruido, ecualiza, −16 LUFS).

**Transcribe otra vez cada frase por separado.** Whisper se brinca repeticiones: si una frase dura mucho más de lo que dice su texto, trae un arranque repetido.
Pídele pedazos de 7 s para encontrarlo. Una palabra rara («Redizas») casi siempre es un término técnico mal oído, no un error de él.

## 3. Tiempos y audio

```bash
python herramientas/pausas.py <id>      # a qué segundo empieza cada renglón
python herramientas/armar.py <id>       # tiempos, movimiento del avatar, efectos y mezcla a −14 LUFS
```

Primero actualiza `guiones/<id>.json` con **lo que dijo**. Si cambia un renglón, corre los dos otra vez. Los efectos van en `sonidos`: `pop`, `toque`, `bien`, `mal`, `sello`,
`aire`, siempre amarrados a un renglón.

## 4. Escenas

Copia `src/Ejemplo.tsx`. `a0(k)` es el segundo en que empieza la frase k y `W(k, i)` su renglón i: **cada objeto entra cuando se nombra**.

- Zona de escena: de y=330 a y=930. Arriba va el subtítulo (y≈176); abajo, la cabeza (desde y≈1045). Una etiqueta de tema cabe en y≈944.
- Una sola idea por escena, de 3 a 5 objetos, texto de 40 px o más. Máximo ~10 s sin que entre algo nuevo.
- Cada escena distinta. Lo único que se repite a propósito es el sello «¿Cómo lo revisas?».
- Piezas: `C` tarjeta, `Fi` renglón con valor, `Rev` sello, `Ma` bien/mal, `Srv` servidor, `Db` base, `Nav` navegador, `Cel` celular, `Li` flecha, `Doc` documento, `Etq` remate,
  `Lose` icono con nombre.
- El video empieza y cierra de noche; en medio, fondo claro.

### Documento con fuente

`<Doc s={s} a={segundo} img="informe.png" rel={alto / ancho} t="Qué es" url="de dónde" marcas={[[x, y, ancho, alto, segundo]]} />`, con las marcas en % de la imagen y el archivo
en `public/fuentes/`.

- Web: captúrala con ventana angosta (500–600 px) y escala 2 o 3; así la letra sale grande.
- PDF: `pdftoppm -r 260 -f <página> -l <página> -png`. Con `pdftotext -bbox` sabes dónde está cada palabra para marcarla.
- Si el renglón se lee chico, recorta solo esa parte. No reescribas ni juntes citas que cambien el sentido.
- Un aviso de cookies oscurece la captura: busca otra página oficial del mismo tema.

## 5. Fotos del avatar

De cinco a siete poses con la misma luz y ropa: serio, señala, palma, lentes, sorpresa, piensa. Recorta el fondo, revisa el pelo y ponlas en `public/yo/` como PNG de 2320×1600
(la foto de 1200×1600 empieza en x=560; lo demás transparente, con los hombros completos). Registra cada una en `POSES`, en `src/Kit.tsx`: primer renglón con pelo, centro de la
cabeza y escala. Una pose que se ve rara se cambia por otra foto real; no se inventa una cara con IA.

## 6. Revisar y renderizar

```bash
node herramientas/cuadros.mjs <id> cuadros          # un cuadro al final de cada escena
node herramientas/cuadros.mjs <id> cuadros 12.4,31  # momentos sueltos
herramientas/render.sh <id>
```

Revisa **también 0.75 s después de que empieza cada escena**: el cuadro final siempre se ve lleno y esconde los arranques vacíos. El primer objeto entra con el primer renglón.

Junta los cuadros en hojas (`ffmpeg -vf tile=7x3`) y busca: texto encimado con el subtítulo, objetos que nunca alcanzan a entrar, escenas vacías, letras cortadas en la orilla, documentos
ilegibles y datos que él no dijo. Después del render comprueba duración, volumen y que el subtítulo coincida con la transcripción del audio final.

Un render a la vez: como referencia, unos 9 minutos para un video de 8:30 a 60 cuadros por segundo. Al entregarlo di qué **no** se revisó, por ejemplo si nadie lo ha visto corrido con sonido.
