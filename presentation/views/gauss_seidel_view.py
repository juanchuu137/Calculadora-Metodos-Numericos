from numerical_methods.linear_systems.gauss_seidel import solve_gauss_seidel
from presentation.views.iterative_method_view import IterativeMethodView


class GaussSeidelView(IterativeMethodView):

    def __init__(self):
        super().__init__(
            title="Método de Gauss-Seidel",
            description=(
                "Resuelve sistemas lineales usando de inmediato los "
                "valores recién calculados en cada iteración."
            ),
            button_text="Calcular con Gauss-Seidel",
            solver=solve_gauss_seidel,
        )
