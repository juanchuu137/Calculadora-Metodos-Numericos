from PySide6.QtWidgets import (
    QGroupBox,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from numerical_methods.linear_systems.jacobi import solve_jacobi
from presentation.components.iterative_parameters import (
    IterativeParametersInput,
)
from presentation.components.matrix_input import MatrixInput
from presentation.components.method_page import MethodPage
from presentation.components.results_table import ResultsTable
from presentation.components.results_text import ResultsText


class JacobiView(MethodPage):

    def __init__(self):
        super().__init__(
            "Método de Jacobi",
            "Resuelve sistemas lineales mediante aproximaciones sucesivas.",
        )

        self.create_jacobi_interface()

    def create_jacobi_interface(self):
        # Entrada de datos
        self.matrix_input = MatrixInput()
        self.parameters_input = IterativeParametersInput(
            self.matrix_input.dimension
        )

        # El vector inicial sigue a la dimensión de la matriz
        self.matrix_input.dimension_changed.connect(
            self.parameters_input.set_dimension
        )

        self.calculate_button = QPushButton("Calcular con Jacobi")
        self.calculate_button.clicked.connect(self.calculate_jacobi)

        # Resultados: resumen + tabla de iteraciones
        self.summary_text = ResultsText()
        self.iterations_table = ResultsTable()

        summary_group = QGroupBox("Resultados")
        summary_layout = QVBoxLayout(summary_group)
        summary_layout.addWidget(self.summary_text)

        self.iterations_group = QGroupBox("Iteraciones")
        iterations_layout = QVBoxLayout(self.iterations_group)
        iterations_layout.addWidget(self.iterations_table)
        self.iterations_group.hide()

        self.main_layout.addWidget(self.matrix_input)
        self.main_layout.addWidget(self.parameters_input)
        self.main_layout.addWidget(self.calculate_button)
        self.main_layout.addWidget(summary_group)
        self.main_layout.addWidget(self.iterations_group)
        self.main_layout.addStretch()

    def calculate_jacobi(self):
        try:
            A, b = self.matrix_input.get_data()
            parameters = self.parameters_input.get_parameters()

            result = solve_jacobi(A, b, **parameters)

            self.show_result(result, parameters)

        except ValueError as error:
            QMessageBox.warning(self, "Error en los datos", str(error))

        except Exception as error:
            QMessageBox.critical(self, "Error de cálculo", str(error))

    # ------------------------------------------------------------------
    # Presentación de resultados
    # ------------------------------------------------------------------
    def show_result(self, result, parameters):
        self.summary_text.show_text(self.build_summary(result, parameters))
        self.show_iterations(result)

    def build_summary(self, result, parameters):
        n_iter = result["n_iterations"]
        error = result["error"]
        rho = result["spectral_radius"]

        # Estado final del cálculo
        if result["converged"]:
            status = (
                f"Convergió en {n_iter} iteraciones "
                f"(error final: {error:.3e})."
            )
        elif result["diverged"]:
            status = (
                f"El método diverge: los valores se volvieron infinitos "
                f"tras {n_iter} iteraciones."
            )
        else:
            status = (
                f"No alcanzó la tolerancia en {n_iter} iteraciones "
                f"(error final: {error:.3e})."
            )

        # Diagnóstico de convergencia teórica
        dominant = "Sí" if result["diagonally_dominant"] else "No"

        if rho < 1:
            verdict = "converge para cualquier x₀ (ρ < 1)"
        else:
            verdict = "no converge (ρ ≥ 1)"

        lines = [
            status,
            "",
            "Diagnóstico de convergencia:",
            f"  Diagonal estrictamente dominante: {dominant}",
            f"  Radio espectral ρ(T) = {rho:.4f} → {verdict}",
            f"  Tolerancia: {parameters['tol']:g}",
            "",
        ]

        if result["diverged"]:
            lines.append("No se obtuvo una solución.")
        else:
            title = (
                "Solución aproximada:"
                if result["converged"]
                else "Última aproximación:"
            )
            lines.append(title)
            lines.extend(
                f"  x{i + 1} = {value:.6f}"
                for i, value in enumerate(result["x"])
            )

        return "\n".join(lines)

    def show_iterations(self, result):
        n = len(result["x"])

        headers = ["k"] + [f"x{i + 1}" for i in range(n)] + ["Error"]

        rows = []
        for step in result["iterations"]:
            error = "—" if step["error"] is None else f"{step['error']:.3e}"
            rows.append(
                [str(step["k"])]
                + [f"{value:.6f}" for value in step["x"]]
                + [error]
            )

        self.iterations_group.show()
        self.iterations_table.show_rows(headers, rows)
