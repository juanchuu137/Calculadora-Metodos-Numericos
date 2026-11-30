from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from presentation.components.input_utils import parse_float
from presentation.components.number_format import format_tolerance


class IterativeParametersInput(QGroupBox):
    """Parámetros de un método iterativo (Jacobi, Gauss-Seidel).

    Contiene el vector inicial, la tolerancia, el máximo de iteraciones y el
    tipo de error. Se adapta a la dimensión de la matriz con `set_dimension`.
    """

    ROW_HEIGHT = 36
    HEADER_HEIGHT = 36

    ERROR_TYPES = (
        ("Absoluto", "absolute"),
        ("Relativo", "relative"),
    )

    def __init__(self, dimension=3, default_x0="0", x0_label=None, parent=None):
        super().__init__("Parámetros del método", parent)

        self.dimension = dimension
        self.default_x0 = default_x0
        self.x0_label_text = x0_label or (
            "Vector inicial x₀ (una celda vacía se toma como 0):"
        )

        # Nombres de las incógnitas (None = x1, x2, ...)
        self.variable_names = None

        self.create_widgets()
        self.create_layout()
        self.update_table()

    def create_widgets(self):
        self.x0_label = QLabel(self.x0_label_text)
        self.x0_label.setWordWrap(True)

        self.x0_table = QTableWidget()
        self.x0_table.verticalHeader().setVisible(False)
        self.x0_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.x0_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.x0_table.horizontalHeader().setFixedHeight(self.HEADER_HEIGHT)
        self.x0_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.x0_table.verticalHeader().setDefaultSectionSize(self.ROW_HEIGHT)

        # La tolerancia se elige como cantidad de decimales de precisión:
        # 6 decimales equivale a una tolerancia de 0.000001
        self.decimals_input = QSpinBox()
        self.decimals_input.setRange(1, 12)
        self.decimals_input.setValue(6)
        self.decimals_input.setSuffix(" decimales")

        self.tolerance_hint = QLabel()
        self.tolerance_hint.setObjectName("hintLabel")

        self.max_iterations_input = QSpinBox()
        self.max_iterations_input.setRange(1, 5000)
        self.max_iterations_input.setValue(100)

        self.error_type_input = QComboBox()
        for text, value in self.ERROR_TYPES:
            self.error_type_input.addItem(text, value)

        self.error_type_input.setToolTip(
            "Se mide con la norma ∞: la mayor diferencia entre una "
            "iteración y la anterior."
        )

    def create_layout(self):
        main_layout = QVBoxLayout(self)

        main_layout.addWidget(self.x0_label)
        main_layout.addWidget(self.x0_table)

        options_layout = QHBoxLayout()
        options_layout.setSpacing(8)

        options_layout.addWidget(QLabel("Precisión:"))
        options_layout.addWidget(self.decimals_input)
        options_layout.addSpacing(8)

        options_layout.addWidget(QLabel("Iteraciones máx.:"))
        options_layout.addWidget(self.max_iterations_input)
        options_layout.addSpacing(8)

        options_layout.addWidget(QLabel("Error:"))
        options_layout.addWidget(self.error_type_input)
        options_layout.addStretch()

        main_layout.addLayout(options_layout)
        main_layout.addWidget(self.tolerance_hint)

        # La frase explicativa se actualiza al cambiar la precisión o el error
        self.decimals_input.valueChanged.connect(self.update_tolerance_hint)
        self.error_type_input.currentIndexChanged.connect(
            self.update_tolerance_hint
        )
        self.update_tolerance_hint()

    def tolerance(self):
        """Tolerancia correspondiente a los decimales elegidos (10^-decimales)."""
        return 10.0 ** (-self.decimals_input.value())

    def update_tolerance_hint(self):
        """Explica la tolerancia en palabras, en decimal o en porcentaje."""
        tolerance = self.tolerance()

        if self.error_type_input.currentData() == "relative":
            text = (
                "Se detiene cuando el error relativo sea menor que "
                f"{format_tolerance(tolerance, as_percent=True)} %"
            )
        else:
            text = (
                "Se detiene cuando el error sea menor que "
                f"{format_tolerance(tolerance)}"
            )

        self.tolerance_hint.setText(text)

    def update_table(self):
        n = self.dimension

        self.x0_table.setRowCount(1)
        self.x0_table.setColumnCount(n)
        self.update_headers()

        # Valor inicial visible
        for i in range(n):
            self.x0_table.setItem(0, i, QTableWidgetItem(self.default_x0))

        frame = 2 * self.x0_table.frameWidth()
        self.x0_table.setFixedHeight(
            self.HEADER_HEIGHT + self.ROW_HEIGHT + frame
        )

    def update_headers(self):
        """Rotula las columnas con los nombres de las incógnitas."""
        names = self.variable_names

        if not names or len(names) != self.dimension:
            names = [f"x{i + 1}" for i in range(self.dimension)]

        self.x0_table.setHorizontalHeaderLabels(list(names))

    def set_variable_names(self, names):
        """Define los nombres de las incógnitas (o None para x1, x2, ...)."""
        self.variable_names = list(names) if names else None
        self.update_headers()

    def set_dimension(self, new_dimension):
        """Cambia la cantidad de componentes conservando lo ya escrito."""
        old_values = [
            self._cell_text(i) for i in range(self.dimension)
        ]

        self.dimension = new_dimension
        self.variable_names = None
        self.update_table()

        for i in range(min(len(old_values), new_dimension)):
            self.x0_table.setItem(0, i, QTableWidgetItem(old_values[i]))

    def _cell_text(self, column):
        item = self.x0_table.item(0, column)
        return item.text() if item is not None else ""

    def get_parameters(self):
        """Devuelve un diccionario listo para pasar a solve_jacobi.

        Una celda vacía del vector inicial se interpreta como 0.
        Lanza ValueError si algún dato no es válido.
        """
        x0 = []

        for i in range(self.dimension):
            text = self._cell_text(i)
            x0.append(parse_float(text, f"x₀[{i + 1}]") if text.strip() else 0.0)

        return {
            "x0": x0,
            "tol": self.tolerance(),
            "max_iter": self.max_iterations_input.value(),
            "error_type": self.error_type_input.currentData(),
        }
