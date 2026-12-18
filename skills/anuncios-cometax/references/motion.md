# Motion graphics

Dos familias. **La que más le gustó es la de verbos con aparatos reales**; empieza por ahí.

## A. Verbos con aparatos e interfaz reales («Suéltalo», 10 s)

La idea que pidió: CometaX como «el Apple del software», solo en imagen. Referencias suyas: los comerciales de Apple donde cada palabra hace lo que
dice, la tipografía que cambia de tamaño con el ritmo y los lanzamientos de interfaz. Se toma la esencia, no los recursos ni el texto de otros.

- **Negro puro, letra tipo Apple** (Inter 600, blanco con un degradado mínimo), palabras de una a tres sílabas al centro o arriba: «Pídelo.» «Cocínalo.»
  «Cóbralo.» «Suéltalo.» Cada palabra **actúa**: se hunde con el toque, se calienta, se vuelve cifra, se cae letra por letra.
- **Nada dibujado.** Rechazó aparatos, comida e interfaces ilustradas («no imagencitas hechas por ti»). Van:
  - **fotos reales** de aparatos con pantalla en blanco (uso libre), nunca un celular vectorial;
  - **la interfaz real** de un producto suyo, capturada haciendo la acción de verdad, con datos de ejemplo.
- **Montaje creíble:** la captura se lleva a las cuatro esquinas de la pantalla (homografía) y se mezcla en *multiplicar*: así conserva brillo, reflejos, muesca y
  dedos. Por eso la foto debe traer la pantalla **blanca**, no negra.
- **Revisar la foto:** logos, relojes de pared con otra hora, pantallas ajenas. Si algo contradice la historia, se borra con textura de la misma foto.
- **Una toma real de él o de Ángel** en el remate o contestando una pregunta. Nada de subtítulos con frases que no dice.
- **Ritmo:** compás de 120, cortes en el golpe, un solo movimiento por golpe que arranca rápido y frena largo, y **un silencio** justo antes del remate.
  Golpes y bajo hechos en código: no hay licencias. 60 cuadros por segundo.
- **Duración:** primero un ejemplo de 10 s; si gusta, la versión completa y las variantes.
- Se puede mostrar el mismo sistema acomodándose a cada ancho con capturas reales de cada tamaño de ventana.

Lo que no funcionó antes de llegar aquí: fondo lavanda con esferas (parecía copia de la referencia), vidrio y cursivas (no era CometaX), aparatos
dibujados aunque fueran en negro (se veían planos y falsos).

## B. Abstracta, con una metáfora que se transforma

Todo en código (Remotion, SVG y CSS), sin generadores de video ni servicios de terceros; lo único externo es la voz.
Piezas hechas con esto: «Tú, a lo tuyo» (36 s) y «Déjalo fluir» (53 s).

### Guion

- **Una sola cosa de principio a fin** que se transforma, y que sirve de metáfora de lo que se vende:
  - «Déjalo fluir» = agua: fuga en un tanque → gotas → anochece → gota suspendida («¿y si nada más… lo soltaras?») → nudo → el nudo se
    endereza en corriente → mar en calma → logo.
  - «Tú, a lo tuyo» = un punto violeta que eres «tú»: rodeado de mensajes → logo → lector de 80 páginas → día del aviso → servidor que entra →
    bloque hecho a la medida → logo.
- Estructura 0–45 s de `guion.md`: gancho dibujable, incógnita, historia, giro donde entra CometaX, resolución, cierre.
- Se vende **quitarse el estrés**, no el software: nada de partes técnicas. Cierres que le gustaron: «danos rienda suelta», «déjalo fluir».
- Las etiquetas de la pantalla son frases de la vida real («¿Me lo autorizas?», «No olvidar lo otro», «18:00 · Junta ¿Por qué no salió?»).

### Cómo se ve

- Fondo casi blanco lavanda con luz que se mueve despacio; tinta casi negra; un solo acento violeta. La noche se usa una vez, cuando la historia
  toca fondo, y volver a la luz es el giro.
- **La palabra que se dice se enciende en violeta** y luego queda en tinta. Entra borrosa y sube apenas. 78–112 px, centrada, máximo 4 renglones.
- Tarjetas blancas con esquinas grandes y sombra suave; una idea por pantalla.
- Nada se corta: el objeto principal viaja entre escenas con una curva continua y una estela corta.
- Cuando el narrador se calla, la animación también: un objeto quieto en pantalla negra vale más que otra escena.

### Tiempos

1. Voz de corrido → `partir-voz.py` → `motion-armar.py <id>`, que saca el segundo de **cada palabra** y mezcla sonidos suaves.
2. Cada evento se ancla a una palabra del guion (`q(línea, 'palabra')`), nunca a un segundo escrito a mano: si cambia la voz, todo se recorre solo.
3. El reconocimiento de voz adelanta a veces la primera palabra tras una pausa («Y», «Sin»). Si dos frases se enciman, retrasa la segunda con un mínimo.

### Revisión

Saca cuadros en **cada cambio de frase** (0.2 s antes y después), no solo a la mitad de la escena: ahí se enciman los textos. Después:
textos que tocan tarjetas, píldoras cortadas en la orilla, palabras solas en el último renglón y etiquetas de la escena anterior que no se fueron.
