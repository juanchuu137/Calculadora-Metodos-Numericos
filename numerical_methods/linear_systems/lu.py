
import numpy as np


def factorize_doolittle(A, tol=1e-12):
    """
    Descompone A en L y U mediante el método de Doolittle.

    L tiene unos en su diagonal principal.
    U es una matriz triangular superior.

    Esta primera versión no utiliza pivoteo.
    """

    A = np.array(A, dtype=float)

    # Validar que A sea una matriz cuadrada
    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise ValueError("La matriz A debe ser cuadrada.")

    if not np.all(np.isfinite(A)):
        raise ValueError("La matriz contiene valores no válidos.")

    n = A.shape[0]

    L = np.eye(n)
    U = np.zeros((n, n))

    steps = []

    for k in range(n):

        # Calcular los elementos de la fila k de U
        for j in range(k, n):
            suma = sum(L[k, s] * U[s, j] for s in range(k))

            U[k, j] = A[k, j] - suma

            steps.append(
                f"U[{k + 1},{j + 1}] = {A[k, j]} - {suma} "
                f"= {U[k, j]}"
            )

        # Verificar que el pivote no sea cero
        if abs(U[k, k]) < tol:
            raise ValueError(
                "No se puede realizar la factorización "
                "sin pivoteo: se encontró un pivote cero."
            )

        # Calcular los elementos debajo de la diagonal de L
        for i in range(k + 1, n):
            suma = sum(L[i, s] * U[s, k] for s in range(k))

            L[i, k] = (A[i, k] - suma) / U[k, k]

            steps.append(
                f"L[{i + 1},{k + 1}] = "
                f"({A[i, k]} - {suma}) / {U[k, k]} "
                f"= {L[i, k]}"
            )

    return L, U, steps


def solve_lu(A, b):
    """
    Resuelve A*x = b utilizando la factorización LU.

    Primero resuelve L*y = b.
    Después resuelve U*x = y.
    """

    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)

    if b.ndim != 1 or b.size != A.shape[0]:
        raise ValueError(
            "El vector b debe tener la misma cantidad de filas que A."
        )

    L, U, steps = factorize_doolittle(A)

    n = len(b)

    # Sustitución hacia adelante: L*y = b
    y = np.zeros(n)

    for i in range(n):
        suma = sum(L[i, j] * y[j] for j in range(i))
        y[i] = (b[i] - suma) / L[i, i]

        steps.append(
            f"y[{i + 1}] = ({b[i]} - {suma}) / {L[i, i]} "
            f"= {y[i]}"
        )

    # Sustitución hacia atrás: U*x = y
    x = np.zeros(n)

    for i in range(n - 1, -1, -1):
        if abs(U[i, i]) < 1e-12:
            raise ValueError(
                "La matriz U tiene un pivote cero."
            )

        suma = sum(U[i, j] * x[j] for j in range(i + 1, n))
        x[i] = (y[i] - suma) / U[i, i]

        steps.append(
            f"x[{i + 1}] = ({y[i]} - {suma}) / {U[i, i]} "
            f"= {x[i]}"
        )

    return {
        "L": L,
        "U": U,
        "y": y,
        "x": x,
        "steps": steps
    }

"""""
# Prueba del algoritmo
if __name__ == "__main__":

    A = [
        [2, 1, 1],
        [4, -6, 0],
        [-2, 7, 2]
    ]

    b = [5, -2, 9]

    result = solve_lu(A, b)

    print("Matriz L:")
    print(result["L"])

    print("\nMatriz U:")
    print(result["U"])

    print("\nVector solución:")
    print(result["x"])

    print("\nProcedimiento:")
    for step in result["steps"]:
        print(step)
        """
