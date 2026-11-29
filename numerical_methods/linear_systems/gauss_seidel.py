import numpy as np

from numerical_methods.linear_systems.iterative_common import (
    ERROR_ABSOLUTE,
    is_diagonally_dominant,
    iteration_error,
    prepare_inputs,
    spectral_radius,
)


def check_convergence(A):
    """
    Analiza si el método de Gauss-Seidel puede converger para la matriz A.

    Devuelve una tupla (diagonal_dominante, radio_espectral):

    - diagonal_dominante: condición suficiente de convergencia.
    - radio_espectral: radio espectral de la matriz de iteración
      T = -(D + L)^-1 U. El método converge para cualquier vector inicial
      si y solo si este valor es menor que 1.

    Requiere que la diagonal de A no tenga ceros.
    """

    A = np.array(A, dtype=float)

    # A = (D + L) + U, con L estrictamente inferior y U estrictamente superior
    lower_with_diagonal = np.tril(A)
    upper = np.triu(A, 1)

    iteration_matrix = np.linalg.solve(lower_with_diagonal, -upper)

    return is_diagonally_dominant(A), spectral_radius(iteration_matrix)


def solve_gauss_seidel(
    A,
    b,
    x0=None,
    tol=1e-6,
    max_iter=100,
    error_type=ERROR_ABSOLUTE,
):
    """
    Resuelve A*x = b mediante el método iterativo de Gauss-Seidel.

    A diferencia de Jacobi, cada componente usa de inmediato los valores
    que ya se calcularon en la misma iteración:

        x_i^(k+1) = (b_i - sum_{j < i} a_ij * x_j^(k+1)
                         - sum_{j > i} a_ij * x_j^(k)) / a_ii

    El proceso termina cuando el error es menor que `tol`, cuando se alcanzan
    `max_iter` iteraciones o cuando los valores dejan de ser finitos.

    Devuelve un diccionario con las mismas claves que `solve_jacobi`:
    x, iterations, converged, diverged, n_iterations, error,
    diagonally_dominant y spectral_radius.
    """

    A, b, x0 = prepare_inputs(
        A, b, x0, tol, max_iter, error_type, "Gauss-Seidel"
    )

    diagonally_dominant, rho = check_convergence(A)

    n = A.shape[0]

    x = x0.copy()
    iterations = [{"k": 0, "x": x.copy(), "error": None}]

    converged = False
    diverged = False
    error = None

    for k in range(1, max_iter + 1):

        x_new = x.copy()

        # Cada componente usa los valores nuevos de las filas anteriores
        with np.errstate(all="ignore"):
            for i in range(n):
                new_part = A[i, :i] @ x_new[:i]
                old_part = A[i, i + 1:] @ x[i + 1:]
                x_new[i] = (b[i] - new_part - old_part) / A[i, i]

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

    result = solve_gauss_seidel(A, b, tol=1e-6)

    print("Convergió:", result["converged"])
    print("Iteraciones:", result["n_iterations"])
    print("Radio espectral:", result["spectral_radius"])
    print("Solución:", result["x"])
