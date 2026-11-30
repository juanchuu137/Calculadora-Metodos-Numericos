from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from numerical_methods.nonlinear_systems.system_parser import detect_variables


class EquationInput(QGroupBox):
    """Ingreso de un sistema de ecuaciones escrito como texto.

    El usuario elige cuántas ecuaciones tiene y las escribe una por línea
    (por ejemplo "x^2 + y^2 = 4"). Las incógnitas se detectan solas.

    Señales:
    - dimension_changed(int): cambió la cantidad de ecuaciones
    - variables_detected(list | None): nombres de las incógnitas detectadas,
      o None si el sistema todavía no es válido. Se emite con una pequeña
      pausa tras dejar de escribir, para no interpretar en cada tecla.
    """

    MIN_DIMENSION = 2
    MAX_DIMENSION = 6
    DEFAULT_DIMENSION = 2
    DETECTION_DELAY_MS = 400

    # Ejemplo que converge bien desde el vector inicial por defecto (1, 1)
    EXAMPLES = ("x^2 + y^2 = 4", "x^2 - y = 1")

    HINT = (
        "Escribe una ecuación por línea con las incógnitas que quieras "
        "(x, y, z…). Puedes usar =, ^ y las funciones sen, cos, tan, exp, "
        "ln (natural), log (base 10), sqrt y abs. Para multiplicar variables "
        "usa *, por ejemplo x*y. Las derivadas se calculan automáticamente."
    )

    dimension_changed = Signal(int)
    variables_detected = Signal(object)

    def __init__(self, parent=None):
        super().__init__("Sistema de ecuaciones", parent)

        self.dimension = self.DEFAULT_DIMENSION

        self.create_widgets()
        self.create_layout()
        self.update_rows()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------
    def create_widgets(self):
        self.dimension_selector = QSpinBox()
        self.dimension_selector.setRange(self.MIN_DIMENSION, self.MAX_DIMENSION)
        self.dimension_selector.setValue(self.dimension)
        self.dimension_selector.valueChanged.connect(self.change_dimension)

        # Se crean todas las filas posibles y se muestran solo las necesarias
        self.rows = []

        for i in range(self.MAX_DIMENSION):
            row = QWidget()
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)

            label = QLabel(f"Ecuación {i + 1}:")
            label.setFixedWidth(85)

            edit = QLineEdit()
            edit.setPlaceholderText(
                f"Ejemplo: {self.EXAMPLES[i]}"
                if i < len(self.EXAMPLES)
                else f"Ecuación {i + 1}"
            )
            edit.textChanged.connect(self.schedule_detection)

            row_layout.addWidget(label)
            row_layout.addWidget(edit)

            self.rows.append((row, edit))

        # Detección de incógnitas con retardo (se reinicia al escribir)
        self.detection_timer = QTimer(self)
        self.detection_timer.setSingleShot(True)
        self.detection_timer.setInterval(self.DETECTION_DELAY_MS)
        self.detection_timer.timeout.connect(self.detect)

        self.hint_label = QLabel(self.HINT)
        self.hint_label.setObjectName("hintLabel")
        self.hint_label.setWordWrap(True)

    def create_layout(self):
        main_layout = QVBoxLayout(self)

        top_layout = QHBoxLayout()
        top_layout.addWidget(QLabel("Cantidad de ecuaciones:"))
        top_layout.addWidget(self.dimension_selector)
        top_layout.addStretch()
        main_layout.addLayout(top_layout)

        for row, _ in self.rows:
            main_layout.addWidget(row)

        main_layout.addWidget(self.hint_label)

    def update_rows(self):
        for i, (row, _) in enumerate(self.rows):
            row.setVisible(i < self.dimension)

    # ------------------------------------------------------------------
    # Comportamiento
    # ------------------------------------------------------------------
    def change_dimension(self, new_dimension):
        self.dimension = new_dimension
        self.update_rows()

        self.dimension_changed.emit(new_dimension)
        self.schedule_detection()

    def schedule_detection(self, *_):
        self.detection_timer.start()

    def detect(self):
        """Detecta las incógnitas y avisa a quien esté escuchando."""
        equations = self.get_equations()

        if all(text.strip() for text in equations):
            self.variables_detected.emit(detect_variables(equations))
        else:
            self.variables_detected.emit(None)

    def get_equations(self):
        """Textos de las ecuaciones visibles (pueden estar vacíos)."""
        return [edit.text() for _, edit in self.rows[: self.dimension]]
