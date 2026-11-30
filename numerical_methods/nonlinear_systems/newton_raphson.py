import numpy as np

from numerical_methods.linear_systems.iterative_common import (
    ERROR_ABSOLUTE,
    iteration_error,
    validate_parameters,
)

# Si el número de condición del jacobiano supera este valor, se considera
# singular: resolver el sistema lineal daría pasos sin sentido
MAX_CONDITION = 1.0 / np.finfo(float).eps

# Si alguna componente supera este valor, se considera que el método diverge.
# Así un crecimiento descontrolado se reporta como divergencia y no como un
# jacobiano "singular" que en realidad es consecuencia de los valores enormes.
DIVERGENCE_LIMIT = 1e8


def _evaluate(function, x):
    """Evalúa una función y devuelve (valor, es_finito)."""
    value = function(x)
    return value, bool(np.all(np.isfinite(value)))


def solve_newton_raphson(
    F,
    J,
    x0,
    tol=1e-6,
    max_iter=100,
    error_type=ERROR_ABSOLUTE,
):
    """
    Resuelve el sistema no lineal F(x) = 0 con el método de Newton-Raphson.

    En cada iteración se resuelve el sistema lineal J(x_k) * dx = -F(x_k) y
    se actualiza x_{k+1} = x_k + dx.

    - F(x): devuelve un arreglo con las n ecuaciones evaluadas en x
    - J(x): devuelve la matriz jacobiana n x n evaluada en x
    - x0: vector inicial

    El proceso termina cuando el error entre iteraciones consecutivas es menor
    que `tol`, cuando se alcanzan `max_iter` iteraciones, cuando los valores
    dejan de ser finitos (o superan DIVERGENCE_LIMIT) o cuando el jacobiano
    es singular.

    Devuelve un diccionario con:

    - x: última aproximación calculada
    - iterations: lista de {"k", "x", "error", "residual"}; incluye k = 0.
      "residual" es max|F(x)| en esa iteración.
    - converged / diverged / singular: estado final
    - n_iterations: cantidad de iteraciones realizadas
    - error: error de la última iteración (None si no hubo iteraciones)
    - residual: max|F(x)| de la última aproximación
    """

    x = np.array(x0, dtype=float)

    if x.ndim != 1 or x.size == 0:
        raise ValueError("El vector inicial no es válido.")

    if not np.all(np.isfinite(x)):
        raise ValueError("El vector inicial contiene valores no válidos.")

    validate_parameters(tol, max_iter, error_type)

    f, finite = _evaluate(F, x)

    if f.shape != x.shape:
        raise ValueError(
            "La cantidad de ecuaciones no coincide con la de incógnitas."
        )

    if not finite:
        raise ValueError(
            "No se pueden evaluar las ecuaciones en el vector inicial. "
            "Pruebe con otro punto de partida (evite dividir por cero o "
            "tomar logaritmos o raíces de números negativos)."
        )

    residual = float(np.max(np.abs(f)))
    iterations = [{"k": 0, "x": x.copy(), "error": None, "residual": residual}]

    converged = False
    diverged = False
    singular = False
    error = None

    for k in range(1, max_iter + 1):

        jacobian, finite = _evaluate(J, x)

        if not finite:
            diverged = True
            break

        # Jacobiano singular: no hay un paso de Newton bien definido
        if np.linalg.cond(jacobian) > MAX_CONDITION:
            singular = True
            break

        try:
            step = np.linalg.solve(jacobian, -f)
        except np.linalg.LinAlgError:
            singular = True
            break

        x_new = x + step
        f_new, finite = _evaluate(F, x_new)

        if not (np.all(np.isfinite(x_new)) and finite):
            diverged = True
            break

        if np.max(np.abs(x_new)) > DIVERGENCE_LIMIT:
            diverged = True
            break

        error = iteration_error(x_new, x, error_type)
        residual = float(np.max(np.abs(f_new)))

        x, f = x_new, f_new
        iterations.append(
            {"k": k, "x": x.copy(), "error": error, "residual": residual}
        )

        if error < tol:
            converged = True
            break

    return {
        "x": x,
        "iterations": iterations,
        "converged": converged,
        "diverged": diverged,
        "singular": singular,
        "n_iterations": len(iterations) - 1,
        "error": error,
        "residual": residual,
    }


def solve_system(equations, x0, **parameters):
    """Atajo: interpreta las ecuaciones escritas y las resuelve.

    Devuelve (sistema_interpretado, resultado). `parameters` son los mismos
    de `solve_newton_raphson` (tol, max_iter, error_type).
    """
    from numerical_methods.nonlinear_systems.system_parser import parse_system

    system = parse_system(equations)

    return system, solve_newton_raphson(system.F, system.J, x0, **parameters)


if __name__ == "__main__":
    # x^2 + y^2 = 4  y  x*y = 1
    system, result = solve_system(["x^2 + y^2 = 4", "x*y = 1"], [2, 0.5])

    print("Incógnitas:", system.variables)
    print("Convergió:", result["converged"])
    print("Iteraciones:", result["n_iterations"])
    print("Solución:", result["x"])
