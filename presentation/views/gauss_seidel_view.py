from presentation.components.method_page import MethodPage


class GaussSeidelView(MethodPage):

    def __init__(self):
        super().__init__(
            "Método de Gauss-Seidel",
            "Resuelve sistemas lineales mediante iteraciones sucesivas."
        )