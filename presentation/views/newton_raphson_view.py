from PySide6.QtWidgets import (
    QGroupBox,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from numerical_methods.nonlinear_systems.newton_raphson import (
    solve_newton_raphson,
)
from numerical_methods.nonlinear_systems.system_parser import parse_system
from presentation.components.equation_input import EquationInput
from presentation.components.iterative_parameters import (
    IterativeParametersInput,
)
from presentation.components.method_page import MethodPage
from presentation.components.number_format import (
    format_error,
    format_tolerance_text,
    format_value,
)
from presentation.components.results_table import ResultsTable
from presentation.components.results_text import ResultsText


def format_matrix_text(rows):
    """Matriz de textos alineada por columnas, para el cuadro de resultados."""
    widths = [max(len(row[j]) for row in rows) for j in range(len(rows[0]))]

    return "\n".join(
        "  [ "
        + "   ".join(cell.ljust(widths[j]) for j, cell in enumerate(row))
        + " ]"
        for row in rows
    )


class NewtonRaphsonView(MethodPage):

    X0_LABEL = (
        "Vector inicial x₀ (punto de partida de la búsqueda; "
        "una celda vacía se toma como 0):"
    )

    def __init__(self):
        super().__init__(
            "Método de Newton-Raphson",
            (
                "Resuelve sistemas de ecuaciones no lineales. Solo escribe "
                "las ecuaciones: el jacobiano se calcula automáticamente."
            ),
        )

        self.create_newton_interface()

    def create_newton_interface(self):
        # Entrada de datos
        self.equation_input = EquationInput()
        self.parameters_input = IterativeParametersInput(
            self.equation_input.dimension,
            default_x0="1",
            x0_label=self.X0_LABEL,
        )

        # El vector inicial sigue a la cantidad de ecuaciones y se rotula
        # con las incógnitas que se detecten (x, y, z...)
        self.equation_input.dimension_changed.connect(
            self.parameters_input.set_dimension
        )
        self.equation_input.variables_detected.connect(
            self.parameters_input.set_variable_names
        )

        self.calculate_button = QPushButton("Calcular con Newton-Raphson")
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

        self.main_layout.addWidget(self.equation_input)
        self.main_layout.addWidget(self.parameters_input)
        self.main_layout.addWidget(self.calculate_button)
        self.main_layout.addWidget(summary_group)
        self.main_layout.addWidget(self.iterations_group)
        self.main_layout.addStretch()

    def calculate(self):
        try:
            system = parse_system(self.equation_input.get_equations())

            # Las columnas del vector inicial quedan rotuladas con las
            # incógnitas, aunque la detección automática aún no haya corrido
            self.parameters_input.set_variable_names(system.variables)
            parameters = self.parameters_input.get_parameters()

            result = solve_newton_raphson(system.F, system.J, **parameters)

            self.show_result(system, result, parameters)

        except ValueError as error:
            QMessageBox.warning(self, "Error en los datos", str(error))

        except Exception as error:
            QMessageBox.critical(self, "Error de cálculo", str(error))

    # ------------------------------------------------------------------
    # Presentación de resultados
    # ------------------------------------------------------------------
    def show_result(self, system, result, parameters):
        relative = parameters["error_type"] == "relative"

        self.summary_text.show_text(
            self.build_summary(system, result, parameters, relative)
        )
        self.show_iterations(system, result, relative)

    def build_status(self, result, relative):
        n_iter = result["n_iterations"]

        error = ""
        if result["error"] is not None:
            error = format_error(result["error"], as_percent=relative)
            error += " %" if relative else ""

        if result["converged"]:
            return f"Convergió en {n_iter} iteraciones (error final: {error})."

        if result["singular"]:
            when = (
                "en el vector inicial"
                if n_iter == 0
                else f"tras {n_iter} iteraciones"
            )
            return (
                f"El jacobiano es singular {when}, por lo que no se puede "
                "continuar. Pruebe con otro vector inicial."
            )

        if result["diverged"]:
            return (
                "El método diverge: los valores crecen sin control o dejan "
                f"de poder calcularse tras {n_iter} iteraciones. "
                "Pruebe con otro vector inicial."
            )

        return (
            f"No alcanzó la tolerancia en {n_iter} iteraciones "
            f"(error final: {error})."
        )

    def build_summary(self, system, result, parameters, relative):
        names = system.variables
        arguments = ", ".join(names)

        lines = [
            self.build_status(result, relative),
            "",
            "Sistema interpretado:",
            *(f"  {equation}" for equation in system.equations),
            "",
            f"Jacobiano J({arguments}):",
            format_matrix_text(system.jacobian_text),
            "",
            "Tolerancia: "
            + format_tolerance_text(parameters["tol"], relative),
            "",
        ]

        if result["diverged"]:
            lines.append("No se obtuvo una solución.")
            return "\n".join(lines)

        title = (
            "Solución aproximada:"
            if result["converged"]
            else "Última aproximación:"
        )
        width = max(len(name) for name in names)

        lines.append(title)
        lines.extend(
            f"  {name.ljust(width)} = {format_value(value)}"
            for name, value in zip(names, result["x"])
        )
        lines.append("")
        lines.append(
            "Residuo (mayor |f| en la solución): "
            + format_error(result["residual"])
        )

        return "\n".join(lines)

    def show_iterations(self, system, result, relative):
        error_header = "Error relativo (%)" if relative else "Error"
        headers = (
            ["k"] + system.variables + ["Residuo máx |f|", error_header]
        )

        rows = []
        for step in result["iterations"]:
            if step["error"] is None:
                error = "—"
            else:
                error = format_error(step["error"], as_percent=relative)

            rows.append(
                [str(step["k"])]
                + [format_value(value) for value in step["x"]]
                + [format_error(step["residual"]), error]
            )

        self.iterations_group.show()
        self.iterations_table.show_rows(headers, rows)
