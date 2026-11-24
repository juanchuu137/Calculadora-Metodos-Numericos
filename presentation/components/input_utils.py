import math


def parse_float(text, label):
    """
    Convierte el texto de una celda en float.

    Acepta coma o punto decimal y notación científica (por ejemplo 1e-6).
    Lanza ValueError con un mensaje claro si está vacío o no es válido.
    """

    text = text.strip()

    if not text:
        raise ValueError(f"Falta ingresar el valor de {label}")

    try:
        value = float(text.replace(",", "."))
    except ValueError:
        raise ValueError(f"El valor de {label} no es válido") from None

    if not math.isfinite(value):
        raise ValueError(f"El valor de {label} no es válido")

    return value
