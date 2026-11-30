import numpy as np
import pytest

from numerical_methods.nonlinear_systems.newton_raphson import (
    solve_newton_raphson,
    solve_system,
)

# x^2 + y^2 = 4 y x*y = 1  ->  x = (sqrt(6)+sqrt(2))/2, y = (sqrt(6)-sqrt(2))/2
CIRCLE_HYPERBOLA = ["x^2 + y^2 = 4", "x*y = 1"]
EXACT = [(np.sqrt(6) + np.sqrt(2)) / 2, (np.sqrt(6) - np.sqrt(2)) / 2]


def test_converges_to_known_solution():
    _, result = solve_system(CIRCLE_HYPERBOLA, [2, 0.5], tol=1e-12)

    assert result["converged"]
    assert not result["diverged"] and not result["singular"]
    assert np.allclose(result["x"], EXACT, atol=1e-10)
    assert result["residual"] < 1e-10


def test_different_starting_point_finds_a_different_solution():
    # El sistema tiene 4 soluciones; el punto inicial decide a cuál se llega
    _, positive = solve_system(CIRCLE_HYPERBOLA, [2, 0.5])
    _, negative = solve_system(CIRCLE_HYPERBOLA, [-2, -0.5])

    assert np.allclose(positive["x"], EXACT, atol=1e-5)
    assert np.allclose(negative["x"], [-EXACT[0], -EXACT[1]], atol=1e-5)


def test_convergence_is_quadratic():
    _, result = solve_system(CIRCLE_HYPERBOLA, [2, 0.5], tol=1e-14)
    errors = [s["error"] for s in result["iterations"][1:]]

    # Cerca de la solución, el error de un paso es ~ el cuadrado del anterior
    assert errors[-2] < errors[-3] ** 1.5
    assert result["n_iterations"] <= 8


def test_iteration_history_is_consistent():
    _, result = solve_system(CIRCLE_HYPERBOLA, [2, 0.5])
    history = result["iterations"]

    assert len(history) == result["n_iterations"] + 1
    assert history[0]["k"] == 0 and history[0]["error"] is None
    assert np.allclose(history[0]["x"], [2, 0.5])
    assert np.allclose(history[-1]["x"], result["x"])
    assert history[-1]["residual"] == pytest.approx(result["residual"])
    assert history[-1]["residual"] < history[0]["residual"]


def test_three_equations():
    # Soluciones: (1, 2, 3) y (0.5, 4, 1.5); el punto inicial decide
    equations = ["x + y + z = 6", "x*y = 2", "y*z = 6"]
    _, result = solve_system(equations, [1.3, 1.8, 3.2])

    assert result["converged"]
    assert np.allclose(result["x"], [1, 2, 3], atol=1e-5)


def test_degenerate_solution_is_reported_as_singular():
    # (1, 1, 1) es solución, pero allí el jacobiano es singular (det = 0)
    equations = ["x^2 + y^2 + z^2 = 3", "x + y + z = 3", "x*y*z = 1"]
    _, result = solve_system(equations, [1, 1, 1])

    assert result["singular"]
    assert not result["converged"]


def test_system_with_trigonometric_and_exponential_terms():
    equations = ["sen(x) + y = 1", "exp(x) - y = 1"]
    system, result = solve_system(equations, [0.5, 0.5])

    assert result["converged"]
    assert np.allclose(system.F(result["x"]), 0, atol=1e-5)


def test_scalar_like_linear_system_converges_in_one_step():
    # En un sistema lineal, Newton converge en un solo paso
    _, result = solve_system(["2x + y = 5", "x - y = 1"], [10, -7], tol=1e-9)

    assert result["converged"]
    assert result["iterations"][1]["residual"] < 1e-9
    assert np.allclose(result["x"], [2, 1])


def test_singular_jacobian_is_reported():
    # En (0, 0) el jacobiano de x^2 + y^2 - 4 es nulo
    _, result = solve_system(CIRCLE_HYPERBOLA, [0, 0])

    assert result["singular"]
    assert not result["converged"]
    assert result["n_iterations"] == 0


def test_always_singular_system():
    # Las dos ecuaciones tienen el mismo gradiente: jacobiano siempre singular
    _, result = solve_system(["x^2 + y^2 = 4", "x^2 + y^2 = 1"], [1, 1])

    assert result["singular"]
    assert not result["converged"]


def test_max_iterations_reached():
    _, result = solve_system(CIRCLE_HYPERBOLA, [2, 0.5], tol=1e-15, max_iter=2)

    assert not result["converged"]
    assert not result["diverged"] and not result["singular"]
    assert result["n_iterations"] == 2


def test_divergence_is_detected():
    # Ejemplo clásico: Newton diverge para arctan(x) = 0 si |x0| > 1.39
    _, result = solve_system(["arctan(x) = 0", "y = 0"], [2, 1])

    assert not result["converged"]
    assert result["diverged"]


def test_same_equation_converges_from_a_closer_start():
    _, result = solve_system(["arctan(x) = 0", "y = 0"], [1, 1])

    assert result["converged"]
    assert np.allclose(result["x"], [0, 0], atol=1e-5)


def test_relative_error_mode():
    _, result = solve_system(
        CIRCLE_HYPERBOLA, [2, 0.5], tol=1e-8, error_type="relative"
    )

    assert result["converged"]
    assert np.allclose(result["x"], EXACT, atol=1e-6)


def test_initial_point_outside_domain_raises_error():
    with pytest.raises(ValueError, match="vector inicial"):
        solve_system(["ln(x) - y", "x - y"], [-1, 0])


@pytest.mark.parametrize(
    "x0, kwargs",
    [
        ([], {}),                                  # vector inicial vacío
        ([np.nan, 1], {}),                         # valores no finitos
        ([1, 1], {"tol": 0}),                      # tolerancia inválida
        ([1, 1], {"max_iter": 0}),                 # iteraciones inválidas
        ([1, 1], {"error_type": "otro"}),          # tipo de error inválido
        ([1, 1, 1], {}),                           # dimensión distinta
    ],
)
def test_invalid_inputs_raise_value_error(x0, kwargs):
    with pytest.raises(ValueError):
        solve_system(CIRCLE_HYPERBOLA, x0, **kwargs)


def test_core_works_with_plain_python_functions():
    # El algoritmo no depende de sympy: acepta cualquier F y J
    def F(x):
        return np.array([x[0] ** 2 - 2])

    def J(x):
        return np.array([[2 * x[0]]])

    result = solve_newton_raphson(F, J, [1.0], tol=1e-12)

    assert result["converged"]
    assert result["x"][0] == pytest.approx(np.sqrt(2))
