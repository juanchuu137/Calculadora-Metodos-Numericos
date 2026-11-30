import numpy as np
import pytest

from numerical_methods.nonlinear_systems.system_parser import (
    detect_variables,
    parse_system,
)


def test_equation_with_equals_and_without_are_equivalent():
    with_equals = parse_system(["x^2 + y^2 = 4", "x*y = 1"])
    without_equals = parse_system(["x^2 + y^2 - 4", "x*y - 1"])

    point = [1.3, 0.7]

    assert np.allclose(with_equals.F(point), without_equals.F(point))
    assert np.allclose(with_equals.J(point), without_equals.J(point))


def test_variables_are_detected_and_ordered():
    system = parse_system(["x + z", "y - z", "x*y - 2"])

    assert system.variables == ["x", "y", "z"]


def test_variables_use_natural_order():
    equations = [f"x{i} - {i}" for i in (10, 2, 1)]

    assert parse_system(equations).variables == ["x1", "x2", "x10"]


def test_jacobian_is_computed_automatically():
    system = parse_system(["x^2 + y^2 = 4", "x*y = 1"])

    # J = [[2x, 2y], [y, x]]
    assert np.allclose(system.J([3, 5]), [[6, 10], [5, 3]])
    assert system.jacobian_text == [["2*x", "2*y"], ["y", "x"]]


def test_jacobian_matches_finite_differences_with_functions():
    system = parse_system(
        ["sen(x) + exp(y) - 3", "ln(x) * y^2 - cos(y)", "sqrt(z) + x*y"]
    )
    point = np.array([1.2, 0.8, 2.5])
    step = 1e-6

    numeric = np.zeros((3, 3))
    for j in range(3):
        shift = np.zeros(3)
        shift[j] = step
        numeric[:, j] = (system.F(point + shift) - system.F(point - shift)) / (
            2 * step
        )

    assert np.allclose(system.J(point), numeric, atol=1e-6)


@pytest.mark.parametrize(
    "text",
    ["2x + 3y - 1", "x(y+1) - 2", "2(x+y) - 1", "1e-3x + y"],
)
def test_implicit_multiplication(text):
    system = parse_system([text, "x - y"])

    assert system.variables == ["x", "y"]
    assert np.all(np.isfinite(system.F([1.0, 2.0])))


def test_constants_pi_and_e():
    system = parse_system(["e^x - y", "pi*x - y"])
    value = system.F([1.0, 0.0])

    assert value[0] == pytest.approx(np.e)
    assert value[1] == pytest.approx(np.pi)


def test_ln_is_natural_and_log_is_base_10():
    system = parse_system(["ln(x) - y", "log(x) - y"])
    value = system.F([100.0, 0.0])

    assert value[0] == pytest.approx(np.log(100))
    assert value[1] == pytest.approx(2.0)


def test_decimal_comma_is_accepted():
    system = parse_system(["0,5x + y - 1", "x - y"])

    assert system.F([2.0, 0.0])[0] == pytest.approx(0.0)


def test_equations_are_shown_in_readable_form():
    system = parse_system(["x^2 + y^2 = 4", "x*y = 1"])

    assert system.equations[0] == "f1(x, y) = x^2 + y^2 - 4 = 0"
    assert "**" not in system.equations[0]


def test_variable_named_like_sympy_objects_is_just_a_variable():
    # S, N e I no deben confundirse con objetos internos de sympy
    system = parse_system(["S + N - 3", "S - N - 1"])

    assert system.variables == ["N", "S"]
    assert np.allclose(system.F([1.0, 2.0]), [0.0, 0.0])


@pytest.mark.parametrize(
    "equations, fragment",
    [
        (["", "x - 1"], "Falta escribir la ecuación 1"),
        (["x + y - 1", "   "], "Falta escribir la ecuación 2"),
        (["x + y = ", "x - y"], "una de las dos partes"),
        (["x = y = 1", "x - y"], "más de un signo"),
        (["x + (y - 1", "x - y"], "No se pudo interpretar"),
        (["sen x + y", "x - y"], "No se pudo interpretar"),
        (["foo(x) + y", "x - y"], "función desconocida: 'foo'"),
        (["x + y; 1", "x - y"], "carácter no permitido"),
        (["x[0] + y", "x - y"], "carácter no permitido"),
        (["__import__('os')", "x - y"], "no permitido"),
        (["x + y + 1 if x else 2", "x - y"], "palabra no permitida"),
        (["sqrt(-1) + x", "x - 1"], "complejos"),
        (["x + y, 2", "x - y"], "coma"),
    ],
)
def test_invalid_equations_raise_clear_errors(equations, fragment):
    with pytest.raises(ValueError, match=fragment):
        parse_system(equations)


def test_mismatched_unknowns_are_reported():
    with pytest.raises(ValueError, match="3 incógnitas"):
        parse_system(["x + y + z", "x - y"])

    with pytest.raises(ValueError, match="1 incógnitas"):
        parse_system(["x + 1", "x - 2"])


def test_glued_variables_get_a_helpful_hint():
    with pytest.raises(ValueError, match=r"x\*y"):
        parse_system(["xy - 1", "x - y"])


def test_detect_variables_never_raises():
    assert detect_variables(["x^2 + y^2 = 4", "x*y = 1"]) == ["x", "y"]
    assert detect_variables(["x^2 +", "x*y = 1"]) is None
    assert detect_variables(["", ""]) is None
