from PySide6.QtWidgets import (
    QGroupBox,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from presentation.components.iterative_parameters import (
    IterativeParametersInput,
)
from presentation.components.matrix_input import MatrixInput
from presentation.components.method_page import MethodPage
from presentation.components.number_format import (
    format_error,
    format_tolerance,
    format_value,
)
from presentation.components.results_table import ResultsTable
from presentation.components.results_text import ResultsText


class IterativeMethodView(MethodPage):
    """Vista base de los métodos iterativos para sistemas lineales.

    Reúne todo lo que Jacobi y Gauss-Seidel tienen en común: ingreso de la
    matriz, parámetros, cálculo, resumen con diagnóstico de convergencia y
    tabla de iteraciones. Cada método solo aporta su título, su descripción,
    el texto del botón y la función `solver` que resuelve el sistema.

    `solver(A, b, x0=..., tol=..., max_iter=..., error_type=...)` debe
    devolver el diccionario de resultados de los métodos iterativos.
    """

    def __init__(self, title, description, button_text, solver):
        super().__init__(title, description)

        self.solver = solver
        self.button_text = button_text

        self.create_interface()

    def create_interface(self):
        # Entrada de datos
        self.matrix_input = MatrixInput()
        self.parameters_input = IterativeParametersInput(
            self.matrix_input.dimension
        )

        # El vector inicial sigue a la dimensión de la matriz
        self.matrix_input.dimension_changed.connect(
            self.parameters_input.set_dimension
        )

        self.calculate_button = QPushButton(self.button_text)
        self.calculate_button.clicked.connect(self.calculate)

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

    def calculate(self):
        try:
            A, b = self.matrix_input.get_data()
            parameters = self.parameters_input.get_parameters()

            result = self.solver(A, b, **parameters)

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
        self.show_iterations(result, parameters["error_type"] == "relative")

    def build_summary(self, result, parameters):
        n_iter = result["n_iterations"]
        rho = result["spectral_radius"]

        relative = parameters["error_type"] == "relative"

        # Los errores se muestran en decimal, o en porcentaje si es relativo
        error = None
        if result["error"] is not None:
            error = format_error(result["error"], as_percent=relative)
            error += " %" if relative else ""

        # Estado final del cálculo
        if result["converged"]:
            status = (
                f"Convergió en {n_iter} iteraciones "
                f"(error final: {error})."
            )
        elif result["diverged"]:
            status = (
                f"El método diverge: los valores se volvieron infinitos "
                f"tras {n_iter} iteraciones."
            )
        else:
            status = (
                f"No alcanzó la tolerancia en {n_iter} iteraciones "
                f"(error final: {error})."
            )

        # Diagnóstico de convergencia teórica
        dominant = "Sí" if result["diagonally_dominant"] else "No"

        if rho < 1:
            verdict = "converge para cualquier x₀ (ρ < 1)"
        else:
            verdict = "no converge (ρ ≥ 1)"

        if relative:
            tolerance_text = (
                f"{format_tolerance(parameters['tol'], as_percent=True)} % "
                "(error relativo)"
            )
        else:
            tolerance_text = (
                f"{format_tolerance(parameters['tol'])} (error absoluto)"
            )

        lines = [
            status,
            "",
            "Diagnóstico de convergencia:",
            f"  Diagonal estrictamente dominante: {dominant}",
            f"  Radio espectral ρ(T) = {rho:.4f} → {verdict}",
            f"  Tolerancia: {tolerance_text}",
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
                f"  x{i + 1} = {format_value(value)}"
                for i, value in enumerate(result["x"])
            )

        return "\n".join(lines)

    def show_iterations(self, result, relative):
        n = len(result["x"])

        error_header = "Error relativo (%)" if relative else "Error"
        headers = ["k"] + [f"x{i + 1}" for i in range(n)] + [error_header]

        rows = []
        for step in result["iterations"]:
            if step["error"] is None:
                error = "—"
            else:
                error = format_error(step["error"], as_percent=relative)
            rows.append(
                [str(step["k"])]
                + [format_value(value) for value in step["x"]]
                + [error]
            )

        self.iterations_group.show()
        self.iterations_table.show_rows(headers, rows)
