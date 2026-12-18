# Motion graphic completa (sin personas ni cámara)

Todo en código (Remotion, SVG y CSS), sin generadores de video ni servicios de terceros; lo único externo es la voz.
Piezas hechas con esto: «Tú, a lo tuyo» (36 s) y «Déjalo fluir» (53 s).

## Guion

- **Una sola cosa de principio a fin** que se transforma, y que sirve de metáfora de lo que se vende:
  - «Déjalo fluir» = agua: fuga en un tanque → gotas → anochece → gota suspendida («¿y si nada más… lo soltaras?») → nudo → el nudo se
    endereza en corriente → mar en calma → logo.
  - «Tú, a lo tuyo» = un punto violeta que eres «tú»: rodeado de mensajes → logo → lector de 80 páginas → día del aviso → servidor que entra →
    bloque hecho a la medida → logo.
- Estructura 0–45 s de `guion.md`: gancho dibujable, incógnita, historia, giro donde entra CometaX, resolución, cierre.
- Se vende **quitarse el estrés**, no el software: nada de partes técnicas. Cierres que le gustaron: «danos rienda suelta», «déjalo fluir».
- Las etiquetas de la pantalla son frases de la vida real («¿Me lo autorizas?», «No olvidar lo otro», «18:00 · Junta ¿Por qué no salió?»).

## Cómo se ve

- Fondo casi blanco lavanda con luz que se mueve despacio; tinta casi negra; un solo acento violeta. La noche se usa una vez, cuando la historia
  toca fondo, y volver a la luz es el giro.
- **La palabra que se dice se enciende en violeta** y luego queda en tinta. Entra borrosa y sube apenas. 78–112 px, centrada, máximo 4 renglones.
- Tarjetas blancas con esquinas grandes y sombra suave; una idea por pantalla.
- Nada se corta: el objeto principal viaja entre escenas con una curva continua y una estela corta.
- Cuando el narrador se calla, la animación también: un objeto quieto en pantalla negra vale más que otra escena.

## Tiempos

1. Voz de corrido → `partir-voz.py` → `motion-armar.py <id>`, que saca el segundo de **cada palabra** y mezcla sonidos suaves.
2. Cada evento se ancla a una palabra del guion (`q(línea, 'palabra')`), nunca a un segundo escrito a mano: si cambia la voz, todo se recorre solo.
3. El reconocimiento de voz adelanta a veces la primera palabra tras una pausa («Y», «Sin»). Si dos frases se enciman, retrasa la segunda con un mínimo.

## Revisión

Saca cuadros en **cada cambio de frase** (0.2 s antes y después), no solo a la mitad de la escena: ahí se enciman los textos. Después:
textos que tocan tarjetas, píldoras cortadas en la orilla, palabras solas en el último renglón y etiquetas de la escena anterior que no se fueron.
