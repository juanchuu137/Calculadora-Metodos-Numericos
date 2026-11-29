import numpy as np

from numerical_methods.linear_systems.iterative_common import (
    ERROR_ABSOLUTE,
    ERROR_RELATIVE,  # noqa: F401  (se reexporta para quien lo importe de aquí)
    is_diagonally_dominant,
    iteration_error,
    prepare_inputs,
    spectral_radius,
)


def check_convergence(A):
    """
    Analiza si el método de Jacobi puede converger para la matriz A.

    Devuelve una tupla (diagonal_dominante, radio_espectral):

    - diagonal_dominante: condición suficiente de convergencia.
    - radio_espectral: radio espectral de la matriz de iteración
      T = -D^-1 (L + U). El método converge para cualquier vector inicial
      si y solo si este valor es menor que 1.

    Requiere que la diagonal de A no tenga ceros.
    """

    A = np.array(A, dtype=float)

    diagonal = np.diag(A)

    # Matriz de iteración: T = -D^-1 (A - D)
    iteration_matrix = -(A - np.diagflat(diagonal)) / diagonal[:, None]

    return is_diagonally_dominant(A), spectral_radius(iteration_matrix)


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

    Devuelve un diccionario con:

    - x: última aproximación calculada
    - iterations: lista de {"k", "x", "error"}; incluye k = 0 (vector inicial)
    - converged: True si se alcanzó la tolerancia
    - diverged: True si los valores se volvieron infinitos o NaN
    - n_iterations: cantidad de iteraciones realizadas
    - error: error de la última iteración (None si no hubo iteraciones)
    - diagonally_dominant, spectral_radius: diagnóstico de convergencia
    """

    A, b, x0 = prepare_inputs(A, b, x0, tol, max_iter, error_type, "Jacobi")

    diagonally_dominant, rho = check_convergence(A)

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

        error = iteration_error(x_new, x, error_type)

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
        "spectral_radius": rho,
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
