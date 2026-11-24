from presentation.components.method_page import MethodPage


class JacobiView(MethodPage):

    def __init__(self):
        super().__init__(
            "Método de Jacobi",
            "Resuelve sistemas lineales mediante aproximaciones sucesivas."
        )