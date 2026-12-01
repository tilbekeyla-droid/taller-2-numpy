import struct
import time
import zlib
from pathlib import Path
import numpy as np


def leer_png_rgb(ruta: Path) -> np.ndarray:
    """Lee un archivo PNG y devuelve un arreglo NumPy de forma (alto, ancho, 3) uint8."""
    data = ruta.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("El archivo no es un PNG válido.")

    ancho = alto = bit_depth = color_type = None
    idat_chunks = []
    pos = 8

    while pos < len(data):
        longitud = struct.unpack(">I", data[pos : pos + 4])[0]
        tipo = data[pos + 4 : pos + 8]
        cuerpo = data[pos + 8 : pos + 8 + longitud]
        pos += 12 + longitud

        if tipo == b"IHDR":
            ancho, alto, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", cuerpo)
            if bit_depth != 8 or color_type not in (2, 6):
                raise ValueError(f"Formato PNG no soportado: bit_depth={bit_depth}, color_type={color_type}")
        elif tipo == b"IDAT":
            idat_chunks.append(cuerpo)
        elif tipo == b"IEND":
            break

    canales = 3 if color_type == 2 else 4
    raw = zlib.decompress(b"".join(idat_chunks))
    stride = ancho * canales
    reconstruida = bytearray(alto * stride)

    def paeth(a: int, b: int, c: int) -> int:
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        if pa <= pb and pa <= pc:
            return a
        return b if pb <= pc else c

    idx = 0
    for y in range(alto):
        filtro = raw[idx]
        idx += 1
        fila = raw[idx : idx + stride]
        idx += stride
        out_start = y * stride
        prev_start = (y - 1) * stride

        for x in range(stride):
            raw_x = fila[x]
            a = reconstruida[out_start + x - canales] if x >= canales else 0
            b = reconstruida[prev_start + x] if y > 0 else 0
            c = reconstruida[prev_start + x - canales] if (y > 0 and x >= canales) else 0

            if filtro == 0:
                val = raw_x
            elif filtro == 1:
                val = (raw_x + a) & 0xFF
            elif filtro == 2:
                val = (raw_x + b) & 0xFF
            elif filtro == 3:
                val = (raw_x + ((a + b) >> 1)) & 0xFF
            elif filtro == 4:
                val = (raw_x + paeth(a, b, c)) & 0xFF
            else:
                raise ValueError(f"Tipo de filtro PNG no soportado: {filtro}")

            reconstruida[out_start + x] = val

    arr = np.frombuffer(bytes(reconstruida), dtype=np.uint8).reshape(alto, ancho, canales)
    return arr[:, :, :3].copy()


def guardar_png_rgb(ruta: Path, arr_rgb: np.ndarray) -> None:
    """Guarda un arreglo NumPy (alto, ancho, 3) uint8 como archivo PNG."""
    arr = np.asarray(arr_rgb, dtype=np.uint8)
    alto, ancho, canales = arr.shape
    if canales != 3:
        raise ValueError("Se espera un arreglo RGB con 3 canales.")

    # Añadimos byte de filtro 0 al inicio de cada fila usando NumPy
    filtros = np.zeros((alto, 1), dtype=np.uint8)
    filas = np.hstack([filtros, arr.reshape(alto, ancho * 3)])
    comprimido = zlib.compress(filas.tobytes(), level=6)

    def chunk(tipo: bytes, cuerpo: bytes) -> bytes:
        crc = zlib.crc32(tipo + cuerpo) & 0xFFFFFFFF
        return struct.pack(">I", len(cuerpo)) + tipo + cuerpo + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", ancho, alto, 8, 2, 0, 0, 0)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", comprimido)
        + chunk(b"IEND", b"")
    )
    ruta.write_bytes(png_bytes)


def main() -> None:
    t_inicio = time.perf_counter()

    ruta_entrada = Path("data/cria-leopardo-nieves.png")
    ruta_salida = Path("data/cria-leopardo-nieves-top10-azul.png")

    imagen = leer_png_rgb(ruta_entrada)
    alto, ancho, _ = imagen.shape

    # Aplanar píxeles a forma (N, 3) usando NumPy
    pixeles = imagen.reshape(-1, 3)

    # 1. Contar frecuencias de colores RGB únicos con NumPy
    colores_unicos, conteos = np.unique(pixeles, axis=0, return_counts=True)
    orden = np.argsort(-conteos)

    colores_ordenados = colores_unicos[orden]
    conteos_ordenados = conteos[orden]

    color_mas_frecuente = colores_ordenados[0]
    frecuencia_maxima = conteos_ordenados[0]

    print(
        f"1. Color RGB más frecuente: "
        f"({int(color_mas_frecuente[0])}, {int(color_mas_frecuente[1])}, {int(color_mas_frecuente[2])}) "
        f"con {int(frecuencia_maxima)} píxeles."
    )

    # 2. Reemplazar los 10 colores más frecuentes por azul RGB (0, 0, 255)
    top_10 = colores_ordenados[:10]
    azul = np.array([0, 0, 255], dtype=np.uint8)

    # Empaquetamos cada RGB (3 bytes uint8) en un entero de 32 bits para comparar rápido en NumPy
    pixeles_u32 = (
        pixeles[:, 0].astype(np.uint32) << 16
        | pixeles[:, 1].astype(np.uint32) << 8
        | pixeles[:, 2].astype(np.uint32)
    )
    top_10_u32 = (
        top_10[:, 0].astype(np.uint32) << 16
        | top_10[:, 1].astype(np.uint32) << 8
        | top_10[:, 2].astype(np.uint32)
    )

    mascara_top_10 = np.isin(pixeles_u32, top_10_u32)
    pixeles_modificados = pixeles.copy()
    pixeles_modificados[mascara_top_10] = azul

    imagen_modificada = pixeles_modificados.reshape(alto, ancho, 3)
    guardar_png_rgb(ruta_salida, imagen_modificada)

    t_fin = time.perf_counter()
    print(f"Imagen modificada guardada en: {ruta_salida}")
    print(f"Tiempo de ejecución: {t_fin - t_inicio:.6f} segundos")


if __name__ == "__main__":
    main()