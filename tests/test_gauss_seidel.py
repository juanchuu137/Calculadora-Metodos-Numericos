import numpy as np
import pytest

from numerical_methods.linear_systems.gauss_seidel import (
    check_convergence,
    solve_gauss_seidel,
)
from numerical_methods.linear_systems.jacobi import (
    check_convergence as jacobi_convergence,
)
from numerical_methods.linear_systems.jacobi import (
    solve_jacobi,
)

# Sistema clásico de libro de texto, solución exacta [1, 2, -1, 1]
A4 = [
    [10, -1, 2, 0],
    [-1, 11, -1, 3],
    [2, -1, 10, -1],
    [0, 3, -1, 8],
]
B4 = [6, 25, -11, 15]

# Jacobi diverge (rho = 1.118) pero Gauss-Seidel converge (rho = 0.5)
A_ONLY_GS = [[2, -1, 1], [2, 2, 2], [-1, -1, 2]]

# Jacobi converge (rho = 0) pero Gauss-Seidel diverge (rho = 2)
A_ONLY_JACOBI = [[1, 2, -2], [1, 1, 1], [2, 2, 1]]

# Tridiagonal: aquí rho(Gauss-Seidel) = rho(Jacobi)^2
A_TRIDIAGONAL = [[4, -1, 0], [-1, 4, -1], [0, -1, 4]]


def test_converges_to_exact_solution():
    result = solve_gauss_seidel(A4, B4, tol=1e-10)

    assert result["converged"]
    assert not result["diverged"]
    assert np.allclose(result["x"], [1, 2, -1, 1], atol=1e-8)
    assert np.allclose(result["x"], np.linalg.solve(A4, B4), atol=1e-8)


def test_first_iteration_uses_newly_computed_values():
    result = solve_gauss_seidel(A4, B4, max_iter=1, tol=1e-30)
    x1 = result["iterations"][1]["x"]

    # Calculado a mano: x1 = 6/10, x2 = (25 + x1)/11 (usa el x1 nuevo)
    assert x1[0] == pytest.approx(0.6)
    assert x1[1] == pytest.approx(25.6 / 11)

    # Jacobi, en cambio, usaría x1 = 0 en esa misma iteración
    jacobi_x1 = solve_jacobi(A4, B4, max_iter=1, tol=1e-30)["iterations"][1]["x"]
    assert jacobi_x1[1] == pytest.approx(25 / 11)
    assert x1[1] != pytest.approx(jacobi_x1[1])


def test_needs_fewer_iterations_than_jacobi():
    gauss = solve_gauss_seidel(A4, B4, tol=1e-8)
    jacobi = solve_jacobi(A4, B4, tol=1e-8)

    assert gauss["converged"] and jacobi["converged"]
    assert gauss["n_iterations"] < jacobi["n_iterations"]


def test_iteration_history_is_consistent():
    x0 = [0.5, 0.5, 0.5, 0.5]
    result = solve_gauss_seidel(A4, B4, x0=x0, tol=1e-6)
    history = result["iterations"]

    assert len(history) == result["n_iterations"] + 1
    assert history[0]["k"] == 0
    assert history[0]["error"] is None
    assert np.allclose(history[0]["x"], x0)
    assert [h["k"] for h in history] == list(range(len(history)))
    assert np.allclose(history[-1]["x"], result["x"])
    assert result["error"] < 1e-6


def test_spectral_radius_of_tridiagonal_is_jacobi_squared():
    _, rho_gauss = check_convergence(A_TRIDIAGONAL)
    _, rho_jacobi = jacobi_convergence(A_TRIDIAGONAL)

    assert rho_gauss == pytest.approx(rho_jacobi**2)


def test_converges_where_jacobi_does_not():
    gauss = solve_gauss_seidel(A_ONLY_GS, [2, 6, 2], tol=1e-8, max_iter=500)
    jacobi = solve_jacobi(A_ONLY_GS, [2, 6, 2], tol=1e-8, max_iter=500)

    assert gauss["spectral_radius"] < 1
    assert gauss["converged"]
    assert np.allclose(gauss["x"], np.linalg.solve(A_ONLY_GS, [2, 6, 2]))

    assert jacobi["spectral_radius"] > 1
    assert not jacobi["converged"]


def test_diverges_where_jacobi_converges():
    gauss = solve_gauss_seidel(A_ONLY_JACOBI, [1, 3, 5], max_iter=60)
    jacobi = solve_jacobi(A_ONLY_JACOBI, [1, 3, 5], tol=1e-8)

    assert gauss["spectral_radius"] == pytest.approx(2)
    assert not gauss["converged"]

    assert jacobi["converged"]


def test_convergence_diagnostics():
    dominant, rho = check_convergence(A4)
    assert dominant is True
    assert rho < 1

    dominant, rho = check_convergence([[1, 2], [3, 1]])
    assert dominant is False
    assert rho > 1


def test_divergence_to_infinity_is_detected():
    result = solve_gauss_seidel([[1, 1000], [1000, 1]], [1, 1], max_iter=5000)

    assert not result["converged"]
    assert result["diverged"]


def test_max_iterations_reached():
    result = solve_gauss_seidel(A4, B4, tol=1e-15, max_iter=2)

    assert not result["converged"]
    assert not result["diverged"]
    assert result["n_iterations"] == 2


def test_relative_error_mode():
    result = solve_gauss_seidel(A4, B4, tol=1e-8, error_type="relative")

    assert result["converged"]
    assert np.allclose(result["x"], [1, 2, -1, 1], atol=1e-6)


def test_zero_on_diagonal_mentions_the_method():
    with pytest.raises(ValueError, match="Gauss-Seidel"):
        solve_gauss_seidel([[0, 1], [1, 2]], [1, 2])


@pytest.mark.parametrize(
    "kwargs",
    [
        {"A": [[1, 2, 3], [4, 5, 6]], "b": [1, 2]},          # no cuadrada
        {"A": [[2, 1], [1, 2]], "b": [1, 2, 3]},             # b de otro tamaño
        {"A": [[2, 1], [1, 2]], "b": [1, 2], "x0": [1]},     # x0 de otro tamaño
        {"A": [[2, 1], [1, 2]], "b": [1, 2], "tol": 0},      # tolerancia inválida
        {"A": [[2, 1], [1, 2]], "b": [1, 2], "max_iter": 0}, # iteraciones inválidas
        {"A": [[2, 1], [1, np.nan]], "b": [1, 2]},           # valores no finitos
        {"A": [[2, 1], [1, 2]], "b": [1, 2], "error_type": "otro"},
    ],
)
def test_invalid_inputs_raise_value_error(kwargs):
    with pytest.raises(ValueError):
        solve_gauss_seidel(**kwargs)
