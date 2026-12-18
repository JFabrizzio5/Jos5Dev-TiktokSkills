# Interfaz tipo Apple

Todo a 1080×1920, como si la pantalla del video **fuera** el celular, o dentro de `obj/celular.png`.

## Medidas que funcionaron

- **Barra de estado:** hora a 40 px, seminegrita, izquierda; wifi y batería a la derecha; isla negra de 256×74 arriba al centro.
- **Colores claro:** fondo `#f5f5f7`, tarjeta `#fff`, texto `#1d1d1f`, secundario `#8e8e93`, azul `#0a7bff`, verde `#2fae52`, rojo `#e5384a`.
- **Colores oscuro:** fondo `#000`, tarjeta `#232428`, texto `#f5f5f7`, secundario `#a0a0a8`, verde `#30d158`.
- **Tarjetas:** radio 44–60 px, sombra doble (una pegada y una amplia). Filas de 168 px con icono de 96, título 45 y apoyo 35.
- **Letra:** Inter 600 en títulos con espaciado −0.03 a −0.05; 500 en apoyos. La tipografía de Apple no se usa: su licencia es solo para sus plataformas.
- **Iconos:** Framework7 Icons (MIT), blancos, en círculo o mosaico con degradado de dos tonos del mismo color.
- **Toque:** un círculo translúcido que aparece, se encoge y el elemento se hunde 10 %.

Nada de logotipos ni nombres de Apple. Las notificaciones llevan textos de negocio creíbles, sin nombres de clientes.

## Cambio de claro a oscuro

1. Alguien lo provoca: el interruptor, la flecha del mapa, el sol que se vuelve luna.
2. Un círculo crece desde ahí y descubre el otro modo (dos dibujos, uno recortado).
3. Textos, tarjetas y barra cambian de color a la vez. Nunca corte seco. La pieza **cierra en oscuro**.

## Mapa real

1. `mapa-descargar.py` baja calles, parques y agua de un recorte de OpenStreetMap.
2. `mapa-armar.py` simplifica y calcula dos rutas sobre las calles: la despejada y la atorada (se penalizan zonas de la primera).
3. `D2Mapa.tsx` lo dibuja en canvas en cada cuadro: paletas clara y oscura, nombres con separación mínima y la ruta **encima** de los nombres.
4. Navegación: el lienzo se inclina 50° con perspectiva y gira con el rumbo de la ruta.
5. **Siempre** va «© OpenStreetMap» en pantalla: lo pide la licencia.
6. El mapa cuenta algo del negocio: destinos que son dudas, atorones con nombre, instrucciones que son beneficios. No es solo ir de un punto a otro.
