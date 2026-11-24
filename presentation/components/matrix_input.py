
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QGroupBox,
    QSizePolicy,
    QHeaderView
)


class MatrixInput(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.dimension = 3

        self.create_widgets()
        self.create_layout()
        self.update_tables()

    def create_widgets(self):

        # Selector de dimensión
        self.dimension_label = QLabel("Dimensión de la matriz:")

        self.dimension_selector = QSpinBox()
        self.dimension_selector.setMinimum(2)
        self.dimension_selector.setMaximum(10)
        self.dimension_selector.setValue(self.dimension)

        self.dimension_selector.valueChanged.connect(
            self.change_dimension
        )

        # Tabla de la matriz A
        self.matrix_label = QLabel("Matriz A")

        self.matrix_table = QTableWidget()

        # Tabla del vector b
        self.vector_label = QLabel("Vector b")

        self.vector_table = QTableWidget()

    def create_layout(self):

        main_layout = QVBoxLayout(self)

        # Selector de dimensión
        dimension_layout = QHBoxLayout()

        dimension_layout.addWidget(self.dimension_label)
        dimension_layout.addWidget(self.dimension_selector)
        dimension_layout.addStretch()

        main_layout.addLayout(dimension_layout)

        # Contenedor de las tablas
        tables_layout = QHBoxLayout()

        # Grupo de matriz A
        matrix_group = QGroupBox("Matriz de coeficientes")
        matrix_layout = QVBoxLayout(matrix_group)

        matrix_layout.addWidget(self.matrix_label)
        matrix_layout.addWidget(self.matrix_table)

        # Grupo de vector b
        vector_group = QGroupBox("Vector de términos independientes")
        vector_layout = QVBoxLayout(vector_group)

        vector_layout.addWidget(self.vector_label)
        vector_layout.addWidget(self.vector_table)

        tables_layout.addWidget(matrix_group, 3)
        tables_layout.addWidget(vector_group, 1)

        main_layout.addLayout(tables_layout)

    def update_tables(self):

        n = self.dimension

        # Configurar matriz A
        self.matrix_table.setRowCount(n)
        self.matrix_table.setColumnCount(n)

        self.matrix_table.setHorizontalHeaderLabels(
            [f"x{i + 1}" for i in range(n)]
        )

        self.matrix_table.setVerticalHeaderLabels(
            [f"Fila {i + 1}" for i in range(n)]
        )
        self.matrix_table.verticalHeader().setFixedWidth(90)
        self.vector_table.verticalHeader().setFixedWidth(90)

        # Configurar vector b
        self.vector_table.setRowCount(n)
        self.vector_table.setColumnCount(1)

        self.vector_table.setHorizontalHeaderLabels(["b"])

        self.vector_table.setVerticalHeaderLabels(
            [f"Fila {i + 1}" for i in range(n)]
        )

        # Ajustar tamaños
        self.matrix_table.horizontalHeader().setStretchLastSection(True)
        self.vector_table.horizontalHeader().setStretchLastSection(True)

        self.matrix_table.resizeColumnsToContents()
        self.vector_table.resizeColumnsToContents()


    def change_dimension(self, new_dimension):

        # Guardar los valores actuales sin validar que estén completos
        old_matrix = []
        old_vector = []

        for i in range(self.dimension):

            matrix_row = []

            for j in range(self.dimension):

                item = self.matrix_table.item(i, j)

                if item is not None:
                    matrix_row.append(item.text())
                else:
                    matrix_row.append("")

            old_matrix.append(matrix_row)

            vector_item = self.vector_table.item(i, 0)

            if vector_item is not None:
                old_vector.append(vector_item.text())
            else:
                old_vector.append("")

        # Actualizar dimensión
        self.dimension = new_dimension

        # Redimensionar las tablas
        self.update_tables()

        # Restaurar los valores que todavía caben
        for i in range(min(len(old_matrix), new_dimension)):

            for j in range(min(len(old_matrix[i]), new_dimension)):

                value = old_matrix[i][j]

                if value != "":
                    self.matrix_table.setItem(
                        i,
                        j,
                        QTableWidgetItem(value)
                    )

            if old_vector[i] != "":
                self.vector_table.setItem(
                    i,
                    0,
                    QTableWidgetItem(old_vector[i])
                )


    def get_data(self):

        n = self.dimension

        matrix = []
        vector = []

        for i in range(n):

            matrix_row = []

            for j in range(n):

                item = self.matrix_table.item(i, j)

                if item is None or not item.text().strip():
                    raise ValueError(
                        f"Falta ingresar el valor de A[{i + 1},{j + 1}]"
                    )

                try:
                    value = float(item.text().replace(",", "."))
                except ValueError:
                    raise ValueError(
                        f"El valor de A[{i + 1},{j + 1}] no es válido"
                    )

                matrix_row.append(value)

            matrix.append(matrix_row)

            vector_item = self.vector_table.item(i, 0)

            if vector_item is None or not vector_item.text().strip():
                raise ValueError(
                    f"Falta ingresar el valor de b[{i + 1}]"
                )

            try:
                vector_value = float(
                    vector_item.text().replace(",", ".")
                )
            except ValueError:
                raise ValueError(
                    f"El valor de b[{i + 1}] no es válido"
                )

            vector.append(vector_value)

        return matrix, vector
    
if __name__ == "__main__":

    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    window = MatrixInput()
    window.setWindowTitle("Prueba de ingreso de matrices")
    window.resize(700, 400)
    window.show()

    sys.exit(app.exec())
