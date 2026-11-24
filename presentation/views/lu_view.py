import numpy as np
from PySide6.QtWidgets import (
    QGroupBox,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
)

from numerical_methods.linear_systems.lu import solve_lu
from presentation.components.matrix_input import MatrixInput
from presentation.components.method_page import MethodPage


def format_array(array):
    """Formatea un arreglo de numpy sin cortes de línea."""
    return np.array2string(
        array, precision=4, suppress_small=True, max_line_width=1000
    )


class LUView(MethodPage):

    EMPTY_HEIGHT = 90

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

        # Área de resultados: texto monoespaciado, seleccionable y sin cortes
        self.results_text = QPlainTextEdit()
        self.results_text.setObjectName("resultsText")
        self.results_text.setReadOnly(True)
        self.results_text.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.results_text.setPlaceholderText("Los resultados aparecerán aquí.")
        self.results_text.setFixedHeight(self.EMPTY_HEIGHT)

        results_group = QGroupBox("Resultados")
        results_layout = QVBoxLayout(results_group)
        results_layout.addWidget(self.results_text)

        # Incorporar componentes a MethodPage
        self.main_layout.addWidget(self.matrix_input)
        self.main_layout.addWidget(self.calculate_button)
        self.main_layout.addWidget(results_group)
        self.main_layout.addStretch()

    def show_results(self, text):
        """Muestra el texto y ajusta la altura para que se vea completo."""
        self.results_text.setPlainText(text)

        lines = text.count("\n") + 1
        line_height = self.results_text.fontMetrics().lineSpacing()

        # Altura exacta + margen + espacio para la barra horizontal
        self.results_text.setFixedHeight(lines * line_height + 45)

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

            self.show_results(output)

        except ValueError as error:
            QMessageBox.warning(self, "Error en los datos", str(error))

        except Exception as error:
            QMessageBox.critical(self, "Error de cálculo", str(error))