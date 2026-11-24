from PySide6.QtWidgets import (
    QGroupBox,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from numerical_methods.linear_systems.lu import solve_lu
from presentation.components.matrix_input import MatrixInput
from presentation.components.method_page import MethodPage
from presentation.components.results_text import ResultsText, format_array


class LUView(MethodPage):

    def __init__(self):
        super().__init__(
            title="Factorización L.U",
            description=(
                "Resuelve sistemas de ecuaciones mediante "
                "la factorización Doolittle."
            ),
        )

        self.create_lu_interface()

    def create_lu_interface(self):
        # Componente de ingreso de matrices
        self.matrix_input = MatrixInput()

        # Botón para calcular
        self.calculate_button = QPushButton("Calcular factorización LU")
        self.calculate_button.clicked.connect(self.calculate_lu)

        # Área de resultados
        self.results_text = ResultsText()

        results_group = QGroupBox("Resultados")
        results_layout = QVBoxLayout(results_group)
        results_layout.addWidget(self.results_text)

        # Incorporar componentes a MethodPage
        self.main_layout.addWidget(self.matrix_input)
        self.main_layout.addWidget(self.calculate_button)
        self.main_layout.addWidget(results_group)
        self.main_layout.addStretch()

    def calculate_lu(self):
        try:
            A, b = self.matrix_input.get_data()
            result = solve_lu(A, b)

            output = (
                f"Matriz L:\n{format_array(result['L'])}\n\n"
                f"Matriz U:\n{format_array(result['U'])}\n\n"
                f"Vector y:\n{format_array(result['y'])}\n\n"
                f"Solución x:\n{format_array(result['x'])}\n\n"
                "Sistema resuelto correctamente."
            )

            self.results_text.show_text(output)

        except ValueError as error:
            QMessageBox.warning(self, "Error en los datos", str(error))

        except Exception as error:
            QMessageBox.critical(self, "Error de cálculo", str(error))
