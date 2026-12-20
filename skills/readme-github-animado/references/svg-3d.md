# 3D dentro de un SVG

No hay cámara ni perspectiva: se finge con matrices. Alcanza para un isométrico limpio y pesa muy poco.

## Los tres planos

| Plano | `matrix(a, b, c, d, x, y)` | Para qué |
|---|---|---|
| Piso | `.866, .5, -.866, .5` | logos acostados, tapas |
| Piso, girado | `.866, -.5, .866, .5` | teclado de la laptop |
| Pared | `.866, -.5, 0, 1` | pantallas de pie |

`svgkit.proyeccion(ox, oy, u)` convierte `(x, y, z)` en píxeles y `svgkit.bloque` dibuja un cubo con sus tres caras.

## De 2D a 3D sin corte

Es el mismo objeto todo el tiempo: se anima de `matrix(1,0,0,1,0,0)` a uno de los planos. Dos detalles:

- **Volumen por capas.** Pon de 8 a 16 copias iguales en el mismo lugar. Juntas son un dibujo plano; al separarse 4 px cada una, son
  un bloque. La de arriba lleva el color claro y las demás el oscuro.
- **Nunca uses una matriz aplastada por completo** (`d = 0`): el navegador no puede interpolarla y el cambio brinca. Usa `.02`.

## Orden de las capas

Un SVG pinta en el orden en que está escrito y eso no se puede animar.

- Isométrico: escribe primero lo de atrás. Ordena por `x + y`, de menor a mayor.
- Algo que da vueltas (el anillo): escríbelo dos veces, una detrás y otra delante, y enciende solo la que toca con `opacity`.
- Lo que viaja por el piso va **antes** que los bloques, para que entre y salga de ellos sin tapar sus letras.

## Que se vea caro

- Un resplandor desenfocado del color de la marca debajo de cada objeto. Con 0.4 a 0.6 de opacidad; más, ensucia.
- La arista de arriba un poco más clara que las caras.
- Letreros encima de los bloques, con fondo casi opaco, y separación suficiente: si dos se tocan, abre la maqueta antes de achicar la letra.
- Una sola cosa llama la atención a la vez. Cuando cae el servidor, es lo único rojo.
- Letra de 22 px o más sobre un lienzo de 1600: en el celular el README mide 340 px de ancho.
