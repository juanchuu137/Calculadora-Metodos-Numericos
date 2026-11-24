
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QGridLayout
)
from PySide6.QtCore import Signal, Qt


class HomeView(QWidget):

    # Señal para comunicar qué método seleccionó el usuario
    method_selected = Signal(str)

    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(35, 30, 35, 30)
        main_layout.setSpacing(20)

        # Título
        title = QLabel("Bienvenido a Numerical Solver")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Selecciona un método numérico para comenzar a resolver."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Contenedor de métodos
        grid = QGridLayout()
        grid.setSpacing(15)

        methods = [
            ("Factorización L.U", "lu"),
            ("Método de Jacobi", "jacobi"),
            ("Gauss-Seidel", "gauss_seidel"),
            ("Newton-Raphson", "newton_raphson")
        ]

        for index, (name, key) in enumerate(methods):

            button = QPushButton(name)
            button.setObjectName("methodCard")
            button.setMinimumHeight(100)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            button.clicked.connect(
                lambda checked=False, method=key:
                self.method_selected.emit(method)
            )

            grid.addWidget(button, index // 2, index % 2)

        main_layout.addLayout(grid)
        main_layout.addStretch()
