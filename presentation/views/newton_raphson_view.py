from presentation.components.method_page import MethodPage


class NewtonRaphsonView(MethodPage):

    def __init__(self):
        super().__init__(
            "Método de Newton-Raphson",
            "Resuelve sistemas no lineales mediante aproximaciones."
        )