
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget
)

from presentation.views.home_view import HomeView
from presentation.views.lu_view import LUView
from presentation.views.jacobi_view import JacobiView
from presentation.views.gauss_seidel_view import GaussSeidelView
from presentation.views.newton_raphson_view import NewtonRaphsonView


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Numerical Solver")
        self.setMinimumSize(1000, 650)

        self.setup_ui()

    def setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Menú lateral
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 25, 15, 20)
        sidebar_layout.setSpacing(10)

        logo = QLabel("NUMERICAL SOLVER")
        logo.setObjectName("logo")

        subtitle = QLabel("Calculadora numérica")
        subtitle.setObjectName("sidebarSubtitle")

        sidebar_layout.addWidget(logo)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(25)

        menu_label = QLabel("MENÚ PRINCIPAL")
        menu_label.setObjectName("menuLabel")

        sidebar_layout.addWidget(menu_label)

        # Contenido central
        self.stack = QStackedWidget()

        # Crear las vistas
        self.home_view = HomeView()
        self.lu_view = LUView()
        self.jacobi_view = JacobiView()
        self.gauss_view = GaussSeidelView()
        self.newton_view = NewtonRaphsonView()

        # Agregar las vistas al Stack
        self.stack.addWidget(self.home_view)
        self.stack.addWidget(self.lu_view)
        self.stack.addWidget(self.jacobi_view)
        self.stack.addWidget(self.gauss_view)
        self.stack.addWidget(self.newton_view)

        # Diccionario de navegación
        self.pages = {
            "home": 0,
            "lu": 1,
            "jacobi": 2,
            "gauss_seidel": 3,
            "newton_raphson": 4
        }

        # Botones del menú
        menu_items = [
            ("Inicio", "home"),
            ("Factorización L.U", "lu"),
            ("Jacobi", "jacobi"),
            ("Gauss-Seidel", "gauss_seidel"),
            ("Newton-Raphson", "newton_raphson")
        ]

        self.menu_buttons = {}

        for name, key in menu_items:

            button = QPushButton(name)
            button.setObjectName("menuButton")
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, page=key:
                self.change_page(page)
            )

            sidebar_layout.addWidget(button)
            self.menu_buttons[key] = button

        sidebar_layout.addStretch()

        footer = QLabel("Métodos Numéricos")
        footer.setObjectName("sidebarFooter")

        sidebar_layout.addWidget(footer)

        # Conectar las tarjetas de inicio
        self.home_view.method_selected.connect(self.change_page)

        # Organizar la ventana
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack)

        # Página inicial
        self.change_page("home")

    def change_page(self, page):

        index = self.pages[page]
        self.stack.setCurrentIndex(index)

        # Actualizar botón seleccionado
        for key, button in self.menu_buttons.items():
            button.setChecked(key == page)
