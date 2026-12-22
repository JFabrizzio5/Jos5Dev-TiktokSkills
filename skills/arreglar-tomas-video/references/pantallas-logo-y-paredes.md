# Pantallas, logo y paredes

## Un número o un texto en una pantalla

De frente se nota pegado. `texto_en_pantalla.py` lo escribe en el plano de la pantalla y lo mueve con ella.

**Aro redondo (velocímetro, reloj).** Un círculo visto de lado es una elipse: con ocho o más puntos sobre el aro sale cuánto está inclinado. Falta saber hacia dónde
queda la derecha: usa algo que en la pantalla sea horizontal, como una barrita o la base de un ícono.

```bash
python3 $S/texto_en_pantalla.py cuadros listo --base 60 --movimiento movimiento.json \
  --elipse "987.2,891.9 970,899.1 956.7,920.6 952.7,945.6 996.7,893.9 1011.7,916.7 1011.7,941.1 993.3,973.9" \
  --horizontal "959.4,968.9 977.8,975.6" --rampa 26:29 --abajo km/h --en 0,-0.09 --cuadros 4,20,46,60,85,112
```

**Pantalla rectangular (celular, laptop, tableta).** Las cuatro esquinas con `--esquinas`.

- **Copia lo que había:** antes de borrar, fíjate en el tamaño, la inclinación, lo borroso y el brillo del número original. Eso es lo que lo hace parte del aparato.
- **Un renglón chico debajo** («km/h») ayuda más que el número perfecto.
- **Que el dato tenga sentido:** un carro andando no marca 0, y la velocidad cambia poco a poco (`--rampa`).
- Lo que pase por delante, como una mano, lo tapa: el script no escribe sobre piel.
- **Tomas volteadas en espejo:** revisa letreros, placas, relojes y números. Lo que se lea al revés se borra o se escribe otra vez.

## El logo real en un objeto

`logo_en_plano.py` lo proyecta en cuatro esquinas (tapa, pared, pantalla). Con `--luz 1` queda encendido, con halo blanco y un toque violeta; con `--luz 0`, impreso.

- **Borra antes la marca que traiga el aparato:** rellena renglón por renglón con el tono de los lados y el mismo grano. Un parche liso se nota.
- En video, las esquinas se miden en el cuadro base y se llevan a los demás con `seguir.py`. Si tiembla más de medio pixel, se ve.
- Refléjalo si la mesa brilla: volteado, borroso y al 20 %. Si el aparato traía un reflejo de otra marca, quítalo también.

### Como luz en el piso

Un faro de cortesía no pinta un logo perfecto. Se calcula como proyector:

- la lámpara va bajo la puerta, con altura e inclinación; el dibujo sale más nítido y fuerte cerca, y borroso y débil lejos;
- la luz **multiplica** la textura del piso, no la tapa;
- gira con la puerta, y la cortan la puerta y el zapato.

Si ya hay una mancha dibujada, primero se limpia el piso con cuadros donde la puerta sigue cerrada.

## Un anuncio en una pared

`anuncio_en_pared.py` busca la pared, la sigue y pone el anuncio **detrás** de plantas, columnas y personas. Hecho una vez, sirve para todas las tomas de ese lugar.

```bash
python3 $S/anuncio_en_pared.py toma.json salida.mp4 --prueba 5,14,36 hoja.jpg     # primero, cuadros de prueba
python3 $S/anuncio_en_pared.py toma.json salida.mp4                              # todo: unos 1,600 cuadros en minuto y medio
```

1. **Sigue solo cosas que estén en la misma pared.** El letrero «no se queda quieto» cuando se siguen también una columna o una jardinera: están más cerca y se mueven distinto. Usa la orilla de la
   azotea y lo que tenga encima (`azotea.py` es el ejemplo, hecho para una terraza). La pared está lejos, así que basta el giro de la cámara: tres números por cuadro, sin suavizar.
2. **Otra toma del mismo lugar no se mide:** `{"video": "otra.mp4", "como": "toma.json"}`. La encuentra sola, aunque cambien la luz o el encuadre.
3. **Qué queda delante se decide por brillo y color,** porque la pared es pareja y lo que la tapa no. Lejos de las plantas solo se respeta algo muy distinto, como una
   mano; si no, las cajitas y manchas de la pared salen flotando sobre el anuncio.
4. **Hereda la luz de la pared** y lleva un poco de bruma: el negro de una pantalla de día es gris muy oscuro.
5. **Se barre con la cámara.** Si la mueven rápido y el anuncio sigue nítido, se nota pegado.
6. **Marco de pantalla.** Una lámina blanca sobre pared blanca parece un hueco si no lleva su marco.
7. **Que quepa en lo que sí se ve:** la orilla que siempre aparece lleva el logo y las palabras; lo demás es adorno.

### Que parezca un espectacular de verdad

Un letrero fijo se siente puesto. `assets/espectacular.html` es una pantalla en **negro y blanco** que da una vuelta cada 8 segundos: logo, se invierte a fondo blanco con
una frase corta, pasan tres palabras y el logo se vuelve a dibujar. Al cambiar el diseño, `espectacular_cuadros.mjs` saca los cuadros. Con `fase` escoges qué lámina
cae en el momento que importa.

**Encenderlo de noche:** con `mascara: true` sale la silueta aparte. Oscurece la toma, deja a la persona iluminada con su recorte y prende solo el anuncio. Funciona
muy bien como final: la cámara vuela hacia el letrero y su logo cae justo donde está el del cierre.

**Tres detalles que lo delataban** (22-dic-2026):

- **Un cuadro tarde.** Al juntar la capa del letrero con la toma, sincroniza por **número de cuadro**, no por tiempo. Con uno de diferencia, baila en cada movimiento.
- **La orilla contra el poste.** El poste va delante: encuentra su orilla en cada cuadro y saca el color de la pared que se le mezcla (`R = F + A·(T − P)`), en vez de recortar con un filo duro.
- **Más pared de la que mediste.** Si la cámara gira, el anuncio tiene que seguir hasta donde llega la pared; si no, se ve cortado en el aire.

**Prueba de que está quieto:** toma la misma columna de pixeles en todos los cuadros y ponlas una junto a otra. La azotea y la orilla del letrero deben dibujar dos líneas paralelas. Si una tiembla y la otra no, sigue mal.

**Revisa toda la toma,** no solo el cuadro que mediste: varios momentos juntos, 10 cuadros seguidos de cerca y los movimientos rápidos.
