
from PySide6.QtWidgets import (
    QPushButton,
    QLabel,
    QMessageBox,
    QGroupBox,
    QVBoxLayout,
    QScrollArea,
    QFrame
)

from presentation.components.method_page import MethodPage
from presentation.components.matrix_input import MatrixInput

from numerical_methods.linear_systems.lu import solve_lu


class LUView(MethodPage):

    def __init__(self):
        super().__init__(
            title="Factorización L.U",
            description=(
                "Resuelve sistemas de ecuaciones mediante "
                "la factorización Doolittle."
            )
        )

        self.create_lu_interface()

    def create_lu_interface(self):

        # Componente de ingreso de matrices
        self.matrix_input = MatrixInput()

        # Botón para calcular
        self.calculate_button = QPushButton(
            "Calcular factorización LU"
        )

        self.calculate_button.clicked.connect(
            self.calculate_lu
        )

        # Área de resultados
        self.results_label = QLabel(
            "Los resultados aparecerán aquí."
        )

        self.results_label.setWordWrap(True)

        results_group = QGroupBox("Resultados")
        results_layout = QVBoxLayout(results_group)
        results_layout.addWidget(self.results_label)

        # Incorporar componentes a MethodPage
        self.main_layout.addWidget(self.matrix_input)
        self.main_layout.addWidget(self.calculate_button)
        self.main_layout.addWidget(results_group)

        self.main_layout.addStretch()

    def calculate_lu(self):

        try:
            # Obtener los datos ingresados
            A, b = self.matrix_input.get_data()

            # Resolver el sistema
            result = solve_lu(A, b)

            # Recuperar los resultados
            L = result["L"]
            U = result["U"]
            y = result["y"]
            x = result["x"]
            steps = result["steps"]

            # Construir el texto de resultados
            output = (
                f"Matriz L:\n{L}\n\n"
                f"Matriz U:\n{U}\n\n"
                f"Vector y:\n{y}\n\n"
                f"Solución x:\n{x}\n\n"
                "Sistema resuelto correctamente."
            )

            self.results_label.setText(output)

        except ValueError as error:

            QMessageBox.warning(
                self,
                "Error en los datos",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error de cálculo",
                str(error)
            )
