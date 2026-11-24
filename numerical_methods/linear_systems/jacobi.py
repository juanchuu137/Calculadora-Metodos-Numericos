import numpy as np

ERROR_ABSOLUTE = "absolute"
ERROR_RELATIVE = "relative"


def check_convergence(A):
    """
    Analiza si el método de Jacobi puede converger para la matriz A.

    Devuelve una tupla (diagonal_dominante, radio_espectral):

    - diagonal_dominante: True si |a_ii| > suma de |a_ij| (j != i) en
      todas las filas. Es una condición suficiente, pero no necesaria.
    - radio_espectral: radio espectral de la matriz de iteración
      T = -D^-1 (L + U). El método converge para cualquier vector inicial
      si y solo si este valor es menor que 1.

    Requiere que la diagonal de A no tenga ceros.
    """

    A = np.array(A, dtype=float)

    diagonal = np.diag(A)
    off_diagonal_sum = np.sum(np.abs(A), axis=1) - np.abs(diagonal)

    diagonally_dominant = bool(np.all(np.abs(diagonal) > off_diagonal_sum))

    # Matriz de iteración: T = -D^-1 (A - D)
    iteration_matrix = -(A - np.diagflat(diagonal)) / diagonal[:, None]
    spectral_radius = float(np.max(np.abs(np.linalg.eigvals(iteration_matrix))))

    return diagonally_dominant, spectral_radius


def _validate_inputs(A, b, x0, tol, max_iter, error_type):
    """Valida los datos del sistema y los parámetros. Lanza ValueError."""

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

    if not tol > 0:
        raise ValueError("La tolerancia debe ser un número mayor que cero.")

    if max_iter < 1:
        raise ValueError("El máximo de iteraciones debe ser al menos 1.")

    if error_type not in (ERROR_ABSOLUTE, ERROR_RELATIVE):
        raise ValueError("El tipo de error no es válido.")

    zero_rows = np.flatnonzero(np.abs(np.diag(A)) < 1e-12)

    if zero_rows.size > 0:
        i = zero_rows[0] + 1
        raise ValueError(
            f"El elemento A[{i},{i}] de la diagonal es cero, por lo que "
            "Jacobi no se puede aplicar. Intente reordenar las ecuaciones."
        )


def solve_jacobi(
    A,
    b,
    x0=None,
    tol=1e-6,
    max_iter=100,
    error_type=ERROR_ABSOLUTE,
):
    """
    Resuelve A*x = b mediante el método iterativo de Jacobi.

    En cada iteración, todas las componentes se calculan usando únicamente
    los valores de la iteración anterior:

        x_i^(k+1) = (b_i - sum_{j != i} a_ij * x_j^(k)) / a_ii

    El proceso termina cuando el error es menor que `tol`, cuando se alcanzan
    `max_iter` iteraciones o cuando los valores dejan de ser finitos.

    El error se calcula con la norma infinito de la diferencia entre
    iteraciones sucesivas:

    - "absolute": max|x^(k+1) - x^(k)|
    - "relative": max|x^(k+1) - x^(k)| / max|x^(k+1)|

    Devuelve un diccionario con:

    - x: última aproximación calculada
    - iterations: lista de {"k", "x", "error"}; incluye k = 0 (vector inicial)
    - converged: True si se alcanzó la tolerancia
    - diverged: True si los valores se volvieron infinitos o NaN
    - n_iterations: cantidad de iteraciones realizadas
    - error: error de la última iteración (None si no hubo iteraciones)
    - diagonally_dominant, spectral_radius: diagnóstico de convergencia
    """

    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)

    if x0 is None:
        x0 = np.zeros(A.shape[0]) if A.ndim == 2 else np.zeros(0)

    x0 = np.array(x0, dtype=float)

    _validate_inputs(A, b, x0, tol, max_iter, error_type)

    diagonally_dominant, spectral_radius = check_convergence(A)

    diagonal = np.diag(A)
    off_diagonal = A - np.diagflat(diagonal)

    x = x0.copy()
    iterations = [{"k": 0, "x": x.copy(), "error": None}]

    converged = False
    diverged = False
    error = None

    for k in range(1, max_iter + 1):

        # Cada componente usa solo valores de la iteración anterior
        with np.errstate(all="ignore"):
            x_new = (b - off_diagonal @ x) / diagonal

        if not np.all(np.isfinite(x_new)):
            diverged = True
            break

        difference = float(np.max(np.abs(x_new - x)))

        if error_type == ERROR_RELATIVE:
            norm = float(np.max(np.abs(x_new)))
            error = difference / norm if norm > 0 else difference
        else:
            error = difference

        x = x_new
        iterations.append({"k": k, "x": x.copy(), "error": error})

        if error < tol:
            converged = True
            break

    return {
        "x": x,
        "iterations": iterations,
        "converged": converged,
        "diverged": diverged,
        "n_iterations": len(iterations) - 1,
        "error": error,
        "diagonally_dominant": diagonally_dominant,
        "spectral_radius": spectral_radius,
    }


if __name__ == "__main__":
    A = [
        [10, -1, 2, 0],
        [-1, 11, -1, 3],
        [2, -1, 10, -1],
        [0, 3, -1, 8],
    ]
    b = [6, 25, -11, 15]

    result = solve_jacobi(A, b, tol=1e-6)

    print("Convergió:", result["converged"])
    print("Iteraciones:", result["n_iterations"])
    print("Radio espectral:", result["spectral_radius"])
    print("Solución:", result["x"])
