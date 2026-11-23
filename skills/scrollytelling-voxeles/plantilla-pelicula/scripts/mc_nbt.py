"""
Lector mínimo de NBT (el formato de los archivos .nbt de estructuras del juego, comprimidos con gzip).
Devuelve dicts, listas y números de Python.
"""
import gzip
import struct

FIN, BYTE, SHORT, INT, LONG, FLOAT, DOUBLE, BYTES, TEXTO, LISTA, COMPUESTO, INTS, LONGS = range(13)


class _Lector:
    def __init__(self, datos):
        self.d = datos
        self.i = 0

    def leer(self, fmt):
        n = struct.calcsize(fmt)
        v = struct.unpack_from('>' + fmt, self.d, self.i)
        self.i += n
        return v[0] if len(v) == 1 else v

    def texto(self):
        n = self.leer('H')
        s = self.d[self.i:self.i + n].decode('utf-8', 'replace')
        self.i += n
        return s

    def valor(self, tipo):
        if tipo == BYTE:
            return self.leer('b')
        if tipo == SHORT:
            return self.leer('h')
        if tipo == INT:
            return self.leer('i')
        if tipo == LONG:
            return self.leer('q')
        if tipo == FLOAT:
            return self.leer('f')
        if tipo == DOUBLE:
            return self.leer('d')
        if tipo == BYTES:
            n = self.leer('i')
            v = list(self.d[self.i:self.i + n])
            self.i += n
            return v
        if tipo == TEXTO:
            return self.texto()
        if tipo == LISTA:
            t = self.leer('b')
            n = self.leer('i')
            return [self.valor(t) for _ in range(n)]
        if tipo == COMPUESTO:
            r = {}
            while True:
                t = self.leer('b')
                if t == FIN:
                    return r
                nombre = self.texto()
                r[nombre] = self.valor(t)
        if tipo == INTS:
            n = self.leer('i')
            return [self.leer('i') for _ in range(n)]
        if tipo == LONGS:
            n = self.leer('i')
            return [self.leer('q') for _ in range(n)]
        raise ValueError(f'tipo NBT desconocido {tipo}')


def leer_nbt(bytes_gzip):
    datos = gzip.decompress(bytes_gzip)
    l = _Lector(datos)
    t = l.leer('b')
    l.texto()
    return l.valor(t)
