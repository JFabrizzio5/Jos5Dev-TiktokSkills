---
name: fondos-zoom-marca
description: Fondos de videollamada con la marca de la empresa para Zoom, Meet o Teams - foto con firma discreta, muro de recepción con el logo en relieve y luces de color, y una versión animada con un cometa que cruza el cielo. Úsala SIEMPRE que pida fondos de Zoom, fondo virtual, fondo para juntas o para Meet, "algo de la marca para mis llamadas", o que el equipo salga con el mismo fondo, aunque no diga "skill".
---

# Fondos de videollamada con la marca

Se juzgan **con una persona enfrente**, no vacíos.

## Reglas

- **El centro es de la persona.** Su cabeza tapa del 35 al 65 % del ancho y casi toda la mitad de abajo. Marca arriba a la izquierda,
  sitio arriba a la derecha.
- Si lo bonito de la foto está al centro (una torre, un edificio), córrelo con `zoom` y `x`.
- **Oscuro y con poco detalle.** Un fondo claro o lleno hace que el recorte de Zoom tiemble en las orillas.
- El color de la marca va en acentos: una tira de luz, un resplandor. No todo el cuadro.
- 1920×1080, JPG de menos de 5 MB. El animado, MP4 sin sonido.
- Usa las fotos de la marca que ya existan antes de generar otras.

## Uso

```bash
python3 scripts/fondos.py datos.json salida/
python3 scripts/cometa.py salida/ciudad.jpg salida/cometa.mp4
```

El formato de `datos.json` está al inicio de `fondos.py`. `cometa.py` necesita un cielo limpio: si la foto ya trae un cometa o un avión,
bórralo antes o se verán dos.

## Al entregar

- Haz cuatro fijos y uno animado: que escoja. El animado gasta más procesador; para una junta larga o una computadora modesta, uno fijo.
- Adviértele que en su pantalla verá el texto al revés por el espejo de Zoom, y que los demás lo ven bien.
- Di que falta probarlo en una llamada real: el recorte depende de su cámara y su luz.
