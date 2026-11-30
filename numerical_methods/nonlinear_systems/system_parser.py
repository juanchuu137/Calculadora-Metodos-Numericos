"""Interpreta sistemas de ecuaciones escritos como texto.

A partir de ecuaciones como "x^2 + y^2 = 4" construye, con sympy, las
funciones F(x) y su jacobiano J(x) (derivadas parciales) listas para
evaluarse con numpy. El usuario solo escribe las ecuaciones: las derivadas
se calculan automáticamente.
"""

import keyword
import re
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

FUNCTION_NAMES = (
    "sin", "cos", "tan", "sen", "tg",
    "asin", "acos", "atan", "arcsen", "arccos", "arctan",
    "sinh", "cosh", "tanh",
    "exp", "ln", "log", "sqrt", "abs",
)
CONSTANT_NAMES = ("pi", "e")

# Solo se aceptan estos caracteres (nada de corchetes, comillas, etc.)
_ALLOWED_CHARS = re.compile(r"[0-9A-Za-z_+\-*/^().,=\s]")

# Número (con notación científica opcional) o identificador, de izquierda a derecha
_TOKEN = re.compile(
    r"(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)"
    r"|([A-Za-z_][A-Za-z_0-9]*)"
)
_DECIMAL_COMMA = re.compile(r"(?<=\d),(?=\d)")


@dataclass
class ParsedSystem:
    """Sistema ya interpretado.

    - variables: nombres de las incógnitas, en el orden de F y J
    - equations: cada ecuación en forma f(x) = 0, como texto
    - jacobian_text: matriz de derivadas parciales, como texto
    - F(x): evalúa el sistema; devuelve un arreglo de n valores
    - J(x): evalúa el jacobiano; devuelve una matriz de n x n
    """

    variables: list
    equations: list
    jacobian_text: list
    F: Callable
    J: Callable


@lru_cache(maxsize=1)
def _sympy_environment():
    """Carga sympy una sola vez (la importación es lenta)."""
    import sympy as sp
    from sympy.parsing.sympy_parser import (
        convert_xor,
        implicit_multiplication,
        parse_expr,
        standard_transformations,
    )

    local_dict = {
        "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
        "sen": sp.sin, "tg": sp.tan,
        "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
        "arcsen": sp.asin, "arccos": sp.acos, "arctan": sp.atan,
        "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
        "exp": sp.exp, "sqrt": sp.sqrt, "abs": sp.Abs,
        # Convención de calculadora: ln es natural y log es base 10
        "ln": sp.log,
        "log": lambda value: sp.log(value, 10),
        "pi": sp.pi,
        "e": sp.E,
    }

    # Espacio de nombres mínimo: así una incógnita llamada S, N o Q no se
    # confunde con objetos internos de sympy
    global_dict = {
        name: getattr(sp, name)
        for name in ("Integer", "Float", "Rational", "Symbol", "Function")
    }

    transformations = standard_transformations + (
        convert_xor,
        implicit_multiplication,
    )

    return sp, parse_expr, transformations, local_dict, global_dict


def _natural_key(name):
    """Orden natural: x1, x2, x10 (y no x1, x10, x2)."""
    return [
        int(part) if part.isdigit() else part
        for part in re.split(r"(\d+)", name)
    ]


def _check_text(text, index):
    """Rechaza caracteres y palabras que no pertenecen a una ecuación."""

    for char in text:
        if not _ALLOWED_CHARS.fullmatch(char):
            raise ValueError(
                f"La ecuación {index} contiene un carácter no permitido: "
                f"'{char}'."
            )

    if "__" in text:
        raise ValueError(f"La ecuación {index} contiene un texto no válido.")

    known = set(FUNCTION_NAMES) | set(CONSTANT_NAMES)

    for match in _TOKEN.finditer(text):
        name = match.group(2)

        if name is None:
            continue

        if keyword.iskeyword(name) or name in ("True", "False", "None"):
            raise ValueError(
                f"La ecuación {index} contiene una palabra no permitida: "
                f"'{name}'."
            )

        followed_by_parenthesis = text[match.end():].lstrip().startswith("(")

        # Un nombre largo seguido de "(" es una función que no conocemos.
        # (Uno corto como x(y+1) se interpreta como multiplicación.)
        if (
            followed_by_parenthesis
            and name not in known
            and len(name) >= 2
            and name.isalpha()
        ):
            raise ValueError(
                f"La ecuación {index} usa una función desconocida: "
                f"'{name}'. Funciones disponibles: "
                "sen, cos, tan, exp, ln, log, sqrt, abs."
            )


def _parse_expression(text, index):
    """Convierte un texto en una expresión de sympy."""

    sp, parse_expr, transformations, local_dict, global_dict = (
        _sympy_environment()
    )

    try:
        expression = parse_expr(
            text,
            local_dict=local_dict,
            global_dict=global_dict,
            transformations=transformations,
            evaluate=True,
        )
    except Exception:  # noqa: BLE001  (sympy lanza muchos tipos de error)
        raise ValueError(
            f"No se pudo interpretar la ecuación {index}. Revise los "
            "paréntesis y los operadores (por ejemplo, escriba sen(x) "
            "en vez de sen x)."
        ) from None

    if not isinstance(expression, sp.Expr):
        raise ValueError(  # noqa: TRY004  (el contrato es ValueError)
            f"No se pudo interpretar la ecuación {index}."
        )

    if expression.has(sp.I):
        raise ValueError(
            f"La ecuación {index} contiene números complejos, que no se "
            "admiten."
        )

    if expression.atoms(sp.core.function.AppliedUndef):
        raise ValueError(
            f"La ecuación {index} usa una función desconocida. Funciones "
            "disponibles: sen, cos, tan, exp, ln, log, sqrt, abs."
        )

    if expression.has(sp.nan, sp.zoo, sp.oo, -sp.oo):
        raise ValueError(
            f"La ecuación {index} no es válida (división por cero o valor "
            "infinito)."
        )

    return expression


def _equation_to_expression(text, index):
    """Devuelve la expresión f tal que la ecuación es f = 0.

    Acepta "lado izquierdo = lado derecho" o solo una expresión (que se
    interpreta como igualada a 0).
    """

    text = text.strip()

    if not text:
        raise ValueError(f"Falta escribir la ecuación {index}.")

    _check_text(text, index)

    # Coma decimal entre dígitos: 0,5 -> 0.5
    text = _DECIMAL_COMMA.sub(".", text)

    if "," in text:
        raise ValueError(
            f"La ecuación {index} tiene una coma fuera de un número. "
            "Use punto o coma solo como separador decimal."
        )

    if text.count("=") > 1:
        raise ValueError(f"La ecuación {index} tiene más de un signo '='.")

    if "=" not in text:
        return _parse_expression(text, index)

    left, right = (side.strip() for side in text.split("="))

    if not left or not right:
        raise ValueError(
            f"A la ecuación {index} le falta una de las dos partes del '='."
        )

    return _parse_expression(left, index) - _parse_expression(right, index)


def _display(expression):
    """Texto legible de una expresión (con ^ en vez de **)."""
    return str(expression).replace("**", "^")


def _unknowns_message(names, n_equations):
    """Mensaje cuando la cantidad de incógnitas no coincide con las ecuaciones."""

    shown = ", ".join(names) if names else "ninguna"

    message = (
        f"El sistema tiene {n_equations} ecuaciones pero {len(names)} "
        f"incógnitas ({shown}). Newton-Raphson necesita la misma cantidad."
    )

    # Ayuda típica: "xy" se lee como una sola incógnita, no como x*y
    glued = [name for name in names if len(name) >= 2 and name.isalpha()]

    if glued:
        name = glued[0]
        message += (
            f" Si '{name}' son varias incógnitas multiplicadas, "
            f"escríbalas con *, por ejemplo {name[0]}*{name[1:]}."
        )

    return message


def parse_system(equations):
    """
    Interpreta una lista de ecuaciones escritas como texto.

    Cada ecuación puede tener la forma "x^2 + y^2 = 4" o "x^2 + y^2 - 4"
    (igualada a 0). Las incógnitas se detectan solas y se ordenan
    alfabéticamente (x1, x2, ..., x10 en orden natural).

    Lanza ValueError con un mensaje claro si algo no es válido, o si la
    cantidad de incógnitas no coincide con la de ecuaciones.
    """

    if len(equations) == 0:
        raise ValueError("Debe escribir al menos una ecuación.")

    sp, _, _, _, _ = _sympy_environment()

    expressions = [
        _equation_to_expression(text, i)
        for i, text in enumerate(equations, start=1)
    ]

    symbols = sorted(
        set().union(*(expr.free_symbols for expr in expressions)),
        key=lambda symbol: _natural_key(symbol.name),
    )

    if len(symbols) != len(expressions):
        raise ValueError(
            _unknowns_message([s.name for s in symbols], len(expressions))
        )

    names = [symbol.name for symbol in symbols]

    jacobian = sp.Matrix(expressions).jacobian(symbols)

    f_function = sp.lambdify(symbols, expressions, modules="numpy")
    j_function = sp.lambdify(symbols, jacobian, modules="numpy")

    n = len(names)

    def check_size(x):
        if len(x) != n:
            raise ValueError(
                f"El vector inicial debe tener {n} componentes, una por "
                f"cada incógnita ({', '.join(names)})."
            )

    def F(x):
        check_size(x)
        with np.errstate(all="ignore"):
            return np.array(f_function(*x), dtype=float)

    def J(x):
        check_size(x)
        with np.errstate(all="ignore"):
            return np.array(j_function(*x), dtype=float)

    arguments = ", ".join(names)

    return ParsedSystem(
        variables=names,
        equations=[
            f"f{i}({arguments}) = {_display(expr)} = 0"
            for i, expr in enumerate(expressions, start=1)
        ],
        jacobian_text=[
            [_display(jacobian[i, j]) for j in range(len(names))]
            for i in range(len(names))
        ],
        F=F,
        J=J,
    )


def detect_variables(equations):
    """Nombres de las incógnitas, o None si el sistema aún no es válido.

    Sirve para etiquetar el vector inicial mientras el usuario escribe.
    """

    try:
        return parse_system(equations).variables
    except ValueError:
        return None
