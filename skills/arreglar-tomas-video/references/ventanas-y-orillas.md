# Ventanas, marcos y orillas de la persona

## 1. Seguir la escena

`seguir.py` compara cada cuadro contra un cuadro base y saca giro, escala y corrimiento.

- El cuadro base es uno nítido, de en medio y con todo a la vista. Ahí se miden **todos** los puntos y trazos.
- Puntos con detalle (esquinas, costuras, tornillos) y repartidos. Nunca manos, cara ni nada que se vea por la ventana.
- Lo que está a otra distancia se mueve distinto: retrovisor, volante y tablero llevan su propia medida (una pieza de `bordes.py` cada uno).
- Revisa los cuadros «con pocos puntos»: suelen ser el primero, los barridos y cuando pasa una mano.

## 2. La orilla del marco, por forma

Si el recorte depende del brillo, falla en tres casos reales: el cielo quemado aclara el hule y la calle se lo come; el fondo oscuro se queda como si fuera marco;
y los números blancos de un reloj se vuelven ventana.

`bordes.py` busca, a lo largo de un trazo, dónde pasa de marco a fondo. Junta la medida de todos los cuadros en una sola curva y a cada cuadro le da un ajuste
chico. Los cuadros malos no mandan.

```json
{"marco":  {"puntos": [[60,262],[299,371],[497,499],[678,680],[731,750]], "hacia": [420,640]},
 "poste":  {"puntos": [[700,461],[668,492],[700,560],[832,751],[888,829]], "hacia": [930,680], "rango": [-14,16]},
 "tablero": {"puntos": [[893,829],[1014,835]], "hacia": [950,700], "rango": [-14,14], "paso": 2, "por_color": true}}
```

- **Una pieza por cosa.** Techo y columna no se mueven igual, aunque se toquen.
- El trazo se hace a ojo, a unos 10 px del borde. En esquinas redondeadas pon más puntos.
- `por_color` cuando el marco no es oscuro (un tablero gris contra la calle).
- Error típico normal: 0.2–0.4 px. Míralo siempre con `--ver`: la línea tiene que caer sobre el borde en todos los cuadros de la hoja.
- Si una pieza se mide mal porque se parece al fondo, hazla seguir a dos vecinas bien medidas en vez de medirla sola.

## 3. Cambiar lo que se ve por el hueco

`cambiar_fondo.py` lee una receta (el formato está en su ayuda). Lo que decide si se nota:

- **El hueco se arma con las orillas medidas** más puntos fijos donde no importa. Lo que va por delante (reloj, espejo) es `tapa`.
- **El hule pegado al cristal** todavía trae el resplandor viejo: los 3 px toman el color de más adentro. Si el marco es una rayita de 4 px, `"fino": true`.
- **`sigue`**: cuánto del movimiento de cámara le toca al fondo. Una calle va de 0.6 a 0.8; un cartel en la pared, 1.
- **Barrido** en el sentido del avance: unos 7 px a 24 cuadros si el coche va a velocidad de ciudad. Sin barrido se ve foto detrás de un recorte.
- **Blancos doblados, no quemados**, y saturación un poco baja, como la cámara del celular.
- **El mismo grano en todo el cuadro**, al final. Es lo que más ayuda a que no se vean dos imágenes.

## 4. La orilla de la persona

El filo claro es el fondo viejo mezclado en los últimos pixeles. En orden:

1. **Mete el corte 1–2 px** y suavízalo.
2. **Estira hacia afuera el color de adentro**, promediando solo pixeles que sí son persona. Si el promedio incluye fondo, el filo regresa.
3. **Rescata los pelitos:** oscuros, cafés y conectados a la barba o al pelo. Lo verde es follaje; lo suelto, basura.
4. **Quita lo claro que se colaba entre los pelos,** solo si viene conectado desde afuera.
5. **En la ropa decide por tono, no por luz:** un reflejo de la tela es claro y se queda; una franja con el verde del fondo viejo se va. Compara contra el color de la
   tela bien adentro, porque junto a la orilla ya viene teñida. La manga es una línea: alísala.
6. **Quita el reflejo de color** del fondo viejo en los 15 px de la orilla.

Las reglas de barba y de ropa no se mezclan: la de barba, aplicada a la manga, le hace mordidas. Por eso la receta pide las zonas aparte.

**Detrás de la orilla va lo que haya al lado, calle o marco.** Si eso se decide por la luz de la piel, se asoma un pedacito de calle junto a la frente.

## 5. Dónde mirar

Quijada, bigote, unión de la frente con el marco, manga, manos sobre el volante, contorno del retrovisor, la columna completa hasta abajo y la orilla del tablero.
