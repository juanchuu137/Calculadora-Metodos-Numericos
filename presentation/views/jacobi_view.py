from numerical_methods.linear_systems.jacobi import solve_jacobi
from presentation.views.iterative_method_view import IterativeMethodView


class JacobiView(IterativeMethodView):

    def __init__(self):
        super().__init__(
            title="Método de Jacobi",
            description=(
                "Resuelve sistemas lineales calculando cada componente "
                "con los valores de la iteración anterior."
            ),
            button_text="Calcular con Jacobi",
            solver=solve_jacobi,
        )
