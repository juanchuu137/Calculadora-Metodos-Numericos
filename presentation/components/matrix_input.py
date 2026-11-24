from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class MatrixInput(QWidget):
    """Componente para ingresar una matriz A (n x n) y un vector b (n)."""

    MIN_DIMENSION = 2
    MAX_DIMENSION = 10
    DEFAULT_DIMENSION = 3
    HEADER_WIDTH = 75          # ancho del encabezado de filas ("Fila 10")
    ROW_HEIGHT = 36
    HEADER_HEIGHT = 36
    MIN_COLUMN_WIDTH = 48      # ancho mínimo legible de una columna
    VECTOR_GROUP_WIDTH = 215   # el vector b siempre es angosto

    def __init__(self, parent=None):
        super().__init__(parent)

        self.dimension = self.DEFAULT_DIMENSION

        self.create_widgets()
        self.create_layout()
        self.update_tables()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------
    def create_widgets(self):
        # Selector de dimensión
        self.dimension_label = QLabel("Dimensión de la matriz:")

        self.dimension_selector = QSpinBox()
        self.dimension_selector.setMinimum(self.MIN_DIMENSION)
        self.dimension_selector.setMaximum(self.MAX_DIMENSION)
        self.dimension_selector.setValue(self.dimension)
        self.dimension_selector.valueChanged.connect(self.change_dimension)

        # Tablas de entrada
        self.matrix_label = QLabel("Matriz A")
        self.matrix_table = QTableWidget()

        self.vector_label = QLabel("Vector b")
        self.vector_table = QTableWidget()

    def create_layout(self):
        main_layout = QVBoxLayout(self)

        # Fila superior: selector de dimensión
        dimension_layout = QHBoxLayout()
        dimension_layout.addWidget(self.dimension_label)
        dimension_layout.addWidget(self.dimension_selector)
        dimension_layout.addStretch()
        main_layout.addLayout(dimension_layout)

        # Fila inferior: tablas de A y b
        tables_layout = QHBoxLayout()

        matrix_group = QGroupBox("Matriz de coeficientes")
        matrix_layout = QVBoxLayout(matrix_group)
        matrix_layout.addWidget(self.matrix_label)
        matrix_layout.addWidget(self.matrix_table)

        vector_group = QGroupBox("Términos independientes")
        vector_layout = QVBoxLayout(vector_group)
        vector_layout.addWidget(self.vector_label)
        vector_layout.addWidget(self.vector_table)

        vector_group.setFixedWidth(self.VECTOR_GROUP_WIDTH)

        tables_layout.addWidget(matrix_group, 1)
        tables_layout.addWidget(vector_group)
        main_layout.addLayout(tables_layout)

    def update_tables(self):
        """Ajusta tamaño y encabezados de las tablas a la dimensión actual."""
        n = self.dimension
        row_labels = [f"Fila {i + 1}" for i in range(n)]

        # Matriz A
        self.matrix_table.setRowCount(n)
        self.matrix_table.setColumnCount(n)
        self.matrix_table.setHorizontalHeaderLabels(
            [f"x{i + 1}" for i in range(n)]
        )
        self.matrix_table.setVerticalHeaderLabels(row_labels)

        # Vector b
        self.vector_table.setRowCount(n)
        self.vector_table.setColumnCount(1)
        self.vector_table.setHorizontalHeaderLabels(["b"])
        self.vector_table.setVerticalHeaderLabels(row_labels)

        # Tamaños: columnas iguales y altura fija según la dimensión
        for table in (self.matrix_table, self.vector_table):
            self.configure_table_size(table, n)

    def configure_table_size(self, table, n):
        """Columnas del mismo ancho y filas fijas; el ancho de columna no baja del mínimo."""
        table.verticalHeader().setFixedWidth(self.HEADER_WIDTH)
        table.verticalHeader().setDefaultSectionSize(self.ROW_HEIGHT)
        table.horizontalHeader().setFixedHeight(self.HEADER_HEIGHT)

        # Todas las columnas comparten el ancho disponible por igual
        header = table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setMinimumSectionSize(self.MIN_COLUMN_WIDTH)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Sin scroll vertical (se ven todas las filas); el horizontal solo si hace falta
        table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # El vector b tiene una sola columna: nunca necesita scroll horizontal
        self.vector_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.adjust_table_heights()

    def adjust_table_heights(self):
        """Altura fija para ver todas las filas, reservando espacio si aparece scroll horizontal."""
        n = self.dimension
        base = self.HEADER_HEIGHT + n * self.ROW_HEIGHT

        frame = 2 * self.matrix_table.frameWidth()
        viewport_width = (
            self.matrix_table.width() - self.HEADER_WIDTH - frame
        )
        needs_scroll = n * self.MIN_COLUMN_WIDTH > viewport_width

        extra = (
            self.matrix_table.horizontalScrollBar().sizeHint().height()
            if needs_scroll
            else 0
        )

        # Ambas tablas con la misma altura para que queden alineadas
        for table in (self.matrix_table, self.vector_table):
            table.setFixedHeight(base + frame + extra)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.adjust_table_heights()

    def showEvent(self, event):
        super().showEvent(event)
        self.adjust_table_heights()

    # ------------------------------------------------------------------
    # Cambio de dimensión
    # ------------------------------------------------------------------
    def _cell_text(self, table, row, col):
        """Devuelve el texto de una celda, o '' si está vacía."""
        item = table.item(row, col)
        return item.text() if item is not None else ""

    def change_dimension(self, new_dimension):
        """Redimensiona las tablas conservando los valores que aún caben."""
        old_n = self.dimension

        # Guardar lo escrito sin exigir que esté completo
        old_matrix = [
            [self._cell_text(self.matrix_table, i, j) for j in range(old_n)]
            for i in range(old_n)
        ]
        old_vector = [
            self._cell_text(self.vector_table, i, 0) for i in range(old_n)
        ]

        self.dimension = new_dimension
        self.update_tables()

        # Restaurar los valores que todavía caben
        for i in range(min(old_n, new_dimension)):
            for j in range(min(old_n, new_dimension)):
                if old_matrix[i][j]:
                    self.matrix_table.setItem(
                        i, j, QTableWidgetItem(old_matrix[i][j])
                    )

            if old_vector[i]:
                self.vector_table.setItem(
                    i, 0, QTableWidgetItem(old_vector[i])
                )

    # ------------------------------------------------------------------
    # Lectura de datos
    # ------------------------------------------------------------------
    def _read_cell(self, table, row, col, label):
        """Lee una celda como float o lanza ValueError con un mensaje claro."""
        text = self._cell_text(table, row, col).strip()

        if not text:
            raise ValueError(f"Falta ingresar el valor de {label}")

        try:
            return float(text.replace(",", "."))
        except ValueError:
            raise ValueError(f"El valor de {label} no es válido") from None

    def get_data(self):
        """Devuelve (A, b) como listas de floats. Lanza ValueError si hay datos inválidos."""
        n = self.dimension

        matrix = [
            [
                self._read_cell(self.matrix_table, i, j, f"A[{i + 1},{j + 1}]")
                for j in range(n)
            ]
            for i in range(n)
        ]

        vector = [
            self._read_cell(self.vector_table, i, 0, f"b[{i + 1}]")
            for i in range(n)
        ]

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