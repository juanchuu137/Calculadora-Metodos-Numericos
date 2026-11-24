import numpy as np
import pytest

from numerical_methods.linear_systems.jacobi import (
    check_convergence,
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


def test_converges_to_exact_solution():
    result = solve_jacobi(A4, B4, tol=1e-10)

    assert result["converged"]
    assert not result["diverged"]
    assert np.allclose(result["x"], [1, 2, -1, 1], atol=1e-8)
    assert np.allclose(result["x"], np.linalg.solve(A4, B4), atol=1e-8)


def test_iteration_history_is_consistent():
    x0 = [0.5, 0.5, 0.5, 0.5]
    result = solve_jacobi(A4, B4, x0=x0, tol=1e-6)
    history = result["iterations"]

    assert len(history) == result["n_iterations"] + 1
    assert history[0]["k"] == 0
    assert history[0]["error"] is None
    assert np.allclose(history[0]["x"], x0)
    assert [h["k"] for h in history] == list(range(len(history)))
    assert np.allclose(history[-1]["x"], result["x"])
    assert result["error"] < 1e-6


def test_first_iteration_uses_only_previous_values():
    # Con x0 = 0, x^(1) = b / diag(A) en Jacobi
    result = solve_jacobi(A4, B4, max_iter=1, tol=1e-30)
    expected = np.array(B4) / np.diag(A4)

    assert np.allclose(result["iterations"][1]["x"], expected)


def test_convergence_diagnostics():
    dominant, rho = check_convergence(A4)
    assert dominant is True
    assert rho < 1

    dominant, rho = check_convergence([[1, 2], [3, 1]])
    assert dominant is False
    assert rho == pytest.approx(np.sqrt(6))


def test_non_convergent_system_is_reported():
    result = solve_jacobi([[1, 2], [3, 1]], [3, 4], max_iter=50)

    assert not result["converged"]
    assert result["spectral_radius"] > 1
    assert result["n_iterations"] == 50 or result["diverged"]


def test_divergence_to_infinity_is_detected():
    result = solve_jacobi([[1, 1000], [1000, 1]], [1, 1], max_iter=5000)

    assert not result["converged"]
    assert result["diverged"]


def test_max_iterations_reached():
    result = solve_jacobi(A4, B4, tol=1e-15, max_iter=2)

    assert not result["converged"]
    assert not result["diverged"]
    assert result["n_iterations"] == 2


def test_relative_error_mode():
    result = solve_jacobi(A4, B4, tol=1e-8, error_type="relative")

    assert result["converged"]
    assert np.allclose(result["x"], [1, 2, -1, 1], atol=1e-6)


def test_zero_on_diagonal_raises_error():
    with pytest.raises(ValueError, match="diagonal"):
        solve_jacobi([[0, 1], [1, 2]], [1, 2])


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
        solve_jacobi(**kwargs)
