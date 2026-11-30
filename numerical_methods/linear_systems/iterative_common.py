"""Utilidades compartidas por los métodos iterativos (Jacobi, Gauss-Seidel)."""

import numpy as np

ERROR_ABSOLUTE = "absolute"
ERROR_RELATIVE = "relative"


def is_diagonally_dominant(A):
    """True si |a_ii| > suma de |a_ij| (j != i) en todas las filas.

    Es una condición suficiente de convergencia, pero no necesaria.
    """
    A = np.array(A, dtype=float)

    diagonal = np.abs(np.diag(A))
    off_diagonal_sum = np.sum(np.abs(A), axis=1) - diagonal

    return bool(np.all(diagonal > off_diagonal_sum))


def spectral_radius(matrix):
    """Radio espectral: mayor valor absoluto de los valores propios."""
    return float(np.max(np.abs(np.linalg.eigvals(matrix))))


def validate_parameters(tol, max_iter, error_type):
    """Valida los parámetros comunes de los métodos iterativos."""

    if not tol > 0:
        raise ValueError("La tolerancia debe ser un número mayor que cero.")

    if max_iter < 1:
        raise ValueError("El máximo de iteraciones debe ser al menos 1.")

    if error_type not in (ERROR_ABSOLUTE, ERROR_RELATIVE):
        raise ValueError("El tipo de error no es válido.")


def prepare_inputs(A, b, x0, tol, max_iter, error_type, method_name):
    """
    Convierte los datos a arreglos de numpy y los valida.

    Devuelve (A, b, x0). Lanza ValueError con un mensaje claro si algo
    no es válido. `method_name` se usa en el mensaje de la diagonal cero.
    """

    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)

    if x0 is None:
        x0 = np.zeros(A.shape[0]) if A.ndim == 2 else np.zeros(0)

    x0 = np.array(x0, dtype=float)

    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise ValueError("La matriz A debe ser cuadrada.")

    n = A.shape[0]

    if not np.all(np.isfinite(A)) or not np.all(np.isfinite(b)):
        raise ValueError("Los datos contienen valores no válidos.")

    if b.ndim != 1 or b.size != n:
        raise ValueError(
            "El vector b debe tener la misma cantidad de filas que A."
        )

    if x0.ndim != 1 or x0.size != n:
        raise ValueError(
            "El vector inicial debe tener la misma dimensión que A."
        )

    if not np.all(np.isfinite(x0)):
        raise ValueError("El vector inicial contiene valores no válidos.")

    validate_parameters(tol, max_iter, error_type)

    zero_rows = np.flatnonzero(np.abs(np.diag(A)) < 1e-12)

    if zero_rows.size > 0:
        i = zero_rows[0] + 1
        raise ValueError(
            f"El elemento A[{i},{i}] de la diagonal es cero, por lo que "
            f"{method_name} no se puede aplicar. "
            "Intente reordenar las ecuaciones."
        )

    return A, b, x0


def iteration_error(x_new, x_old, error_type):
    """Error entre dos iteraciones consecutivas, con la norma infinito.

    - "absolute": max|x_new - x_old|
    - "relative": max|x_new - x_old| / max|x_new|
    """
    difference = float(np.max(np.abs(x_new - x_old)))

    if error_type == ERROR_RELATIVE:
        norm = float(np.max(np.abs(x_new)))
        return difference / norm if norm > 0 else difference

    return difference
