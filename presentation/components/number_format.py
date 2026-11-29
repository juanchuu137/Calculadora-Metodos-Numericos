from decimal import Decimal

import numpy as np

# Valores a partir de los cuales se muestra "> 1000000000" en vez del número
# completo (evita cifras de 20 dígitos cuando un método diverge)
DISPLAY_LIMIT = 1e9


def _limit_text():
    return f"{DISPLAY_LIMIT:.0f}"


def format_tolerance(tolerance, as_percent=False):
    """
    Devuelve la tolerancia en texto decimal, sin notación científica.

    format_tolerance(1e-6)                    -> "0.000001"
    format_tolerance(1e-6, as_percent=True)   -> "0.0001"   (1e-6 = 0.0001 %)
    """

    value = Decimal(repr(float(tolerance)))

    if as_percent:
        value = value.scaleb(2)

    return format(value, "f")


def format_error(error, as_percent=False):
    """
    Devuelve un error con 4 cifras significativas, sin notación científica.

    format_error(8.731e-07)                  -> "0.0000008731"
    format_error(0.01234, as_percent=True)   -> "1.234"
    """

    value = float(error) * 100 if as_percent else float(error)

    if value >= DISPLAY_LIMIT:
        return f"> {_limit_text()}"

    return np.format_float_positional(
        value, precision=4, unique=False, fractional=False, trim="-"
    )


def format_value(value, decimals=6):
    """
    Devuelve un valor con `decimals` decimales, sin notación científica.

    Los valores muy grandes (por ejemplo cuando un método diverge) se
    muestran como "> 1000000000" o "< -1000000000".
    """

    value = float(value)

    if value >= DISPLAY_LIMIT:
        return f"> {_limit_text()}"

    if value <= -DISPLAY_LIMIT:
        return f"< -{_limit_text()}"

    return f"{value:.{decimals}f}"
