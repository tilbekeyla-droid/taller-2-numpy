import numpy as np
from tqdm import tqdm


def main() -> None:
    # Generador aleatorio reproducible
    rng = np.random.default_rng(seed=42)

    num_matrices = 100
    dimension = 50  # Matrices cuadradas de 50x50 compatibles para multiplicación encadenada

    # Generamos las 100 matrices aleatorias
    matrices = [
        rng.normal(loc=0.0, scale=0.1, size=(dimension, dimension))
        for _ in range(num_matrices)
    ]

    resultados = []

    # La primera multiplica a la segunda, a la tercera, etc.
    # La segunda multiplica a la tercera, la cuarta, etc.
    for i in tqdm(range(num_matrices - 1), desc="Multiplicando secuencias de matrices"):
        producto_acumulado = np.dot(matrices[i], matrices[i + 1])

        for j in range(i + 2, num_matrices):
            producto_acumulado = np.dot(producto_acumulado, matrices[j])

        resultados.append(producto_acumulado)

    print(f"\nSecuencias completadas: {len(resultados)}")
    print(f"Dimensión de cada matriz resultante: {resultados[0].shape}")


if __name__ == "__main__":
    main()