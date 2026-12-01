from pathlib import Path
import numpy as np


def cargar_valores_euros(ruta_csv: Path) -> np.ndarray:
    """Carga los valores numéricos de un CSV de cierres en un arreglo NumPy."""
    try:
        datos = np.loadtxt(ruta_csv, delimiter=",", dtype=np.float64)
    except ValueError:
        # Si el archivo incluye fila de cabecera (ej. "cierre")
        datos = np.loadtxt(ruta_csv, delimiter=",", skiprows=1, dtype=np.float64)
    return np.atleast_1d(datos)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    # Si el script está en la raíz del proyecto (ej. "Taller 2"), apunta a "Taller 2/data"
    carpeta_data = base_dir / "data"

    ruta_entrada = carpeta_data / "cierres.csv"
    ruta_salida = carpeta_data / "cierre_aceptable.csv"

    valores = cargar_valores_euros(ruta_entrada)

    # 1. Recortar valores fuera del rango [95.0, 105.0]
    recortados = np.clip(valores, 95.0, 105.0)

    # 2. Redondear a céntimos (2 decimales) con numpy.rint
    redondeados = np.rint(recortados * 100.0) / 100.0

    # Guardar en data/cierre_aceptable.csv con formato de céntimos (2 decimales)
    np.savetxt(ruta_salida, redondeados, delimiter=",", fmt="%.2f")
    print(f"Archivo generado en: {ruta_salida}")


if __name__ == "__main__":
    main()