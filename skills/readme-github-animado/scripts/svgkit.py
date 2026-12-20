"""Piezas comunes para SVG animados que GitHub sí muestra: letra convertida a trazos, imágenes incrustadas y respeto a «menos movimiento».

GitHub enseña los SVG como <img>: no corre JavaScript ni baja fuentes o imágenes externas. Por eso todo va dentro del archivo.
Requiere: pip3 install fonttools pillow
"""
import base64, io
from fontTools.ttLib import TTCollection, TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

MENOS_MOVIMIENTO = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'


def fuente(ruta, nombre=None):
    """TTF/OTF, o una cara de un .ttc por su nombre completo: fuente('/System/Library/Fonts/Avenir Next.ttc', 'Avenir Next Bold')."""
    if not ruta.lower().endswith('.ttc'):
        return TTFont(ruta)
    caras = TTCollection(ruta).fonts
    for f in caras:
        if f['name'].getDebugName(4) == nombre:
            return f
    raise SystemExit(f"No está «{nombre}». Hay: {', '.join(str(f['name'].getDebugName(4)) for f in caras)}")


def ancho(t, f, s):
    c, h = f.getBestCmap(), f['hmtx']
    return sum(h[c[ord(x)]][0] for x in t) * s / f['head'].unitsPerEm


def texto(t, f, s, x, y, color='#fff', anclaje='inicio', extra=''):
    """Devuelve un <path> con el texto. `y` es la línea base. anclaje: inicio, centro o fin."""
    c, gs, k = f.getBestCmap(), f.getGlyphSet(), s / f['head'].unitsPerEm
    faltan = {ch for ch in t if ord(ch) not in c}
    if faltan:
        raise SystemExit(f'La fuente no tiene: {" ".join(sorted(faltan))}')
    x -= {'inicio': 0, 'centro': .5, 'fin': 1}[anclaje] * ancho(t, f, s)
    p = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
    for ch in t:
        g = c[ord(ch)]
        gs[g].draw(TransformPen(p, (k, 0, 0, -k, x, y)))
        x += f['hmtx'][g][0] * k
    return f'<path d="{p.getCommands()}" fill="{color}" {extra}/>'


def incrustar(im, formato='WEBP', calidad=85):
    b = io.BytesIO()
    im.save(b, formato, quality=calidad)
    return f'data:image/{formato.lower()};base64,' + base64.b64encode(b.getvalue()).decode()


def guardar(ruta, w, h, css, cuerpo, descripcion, radio=28):
    alt = descripcion.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{alt}">'
         f'<style>{css}{MENOS_MOVIMIENTO}</style><clipPath id="orilla"><rect width="{w}" height="{h}" rx="{radio}"/></clipPath>'
         f'<g clip-path="url(#orilla)">{cuerpo}</g></svg>')
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(s)
    print(f'{ruta}: {len(s) // 1024} KB')


# ---- maquetas isométricas
def proyeccion(ox, oy, u):
    """Devuelve iso(x, y, z) → píxeles. (ox, oy) es dónde cae el origen y `u` cuántos píxeles mide una unidad."""
    return lambda x, y, z=0: (ox + (x - y) * .8660254 * u, oy + (x + y) * .5 * u - z * u)


def poligono(puntos, color, extra=''):
    return f'<path d="M{"L".join(f"{a:.1f} {b:.1f}" for a, b in puntos)}Z" fill="{color}" {extra}/>'


def bloque(iso, x, y, w, d, h, z=0, tapa='#4c3a86', izq='#2a2050', der='#1a1436', orilla='#7c5fd6'):
    """Bloque con centro en (x, y): tapa, cara izquierda y cara derecha, con la arista de arriba iluminada."""
    a, b, c, e, t = x - w / 2, x + w / 2, y - d / 2, y + d / 2, z + h
    return (poligono([iso(a, e, z), iso(b, e, z), iso(b, e, t), iso(a, e, t)], izq)
            + poligono([iso(b, c, z), iso(b, e, z), iso(b, e, t), iso(b, c, t)], der)
            + poligono([iso(a, c, t), iso(b, c, t), iso(b, e, t), iso(a, e, t)], tapa, f'stroke="{orilla}" stroke-width="1.6" stroke-linejoin="round"'))
