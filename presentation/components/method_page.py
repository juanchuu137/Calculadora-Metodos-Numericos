from PySide6.QtWidgets import QFrame, QLabel, QScrollArea, QVBoxLayout, QWidget


class MethodPage(QWidget):
    """Página base de un método: título, descripción y un área con scroll.

    Las vistas hijas agregan su contenido a `self.main_layout`. Si el contenido
    no cabe en la ventana, aparece una barra de desplazamiento en lugar de
    comprimir los componentes.
    """

    def __init__(self, title, description):
        super().__init__()

        # Contenedor exterior con scroll
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        outer_layout.addWidget(scroll)

        # Contenido real de la página
        content = QWidget()
        content.setObjectName("pageContent")
        scroll.setWidget(content)

        self.main_layout = QVBoxLayout(content)
        self.main_layout.setContentsMargins(35, 30, 35, 30)
        self.main_layout.setSpacing(15)

        heading = QLabel(title)
        heading.setObjectName("pageTitle")

        subtitle = QLabel(description)
        subtitle.setObjectName("pageSubtitle")
        # Si la descripción es larga, se ajusta en vez de ensanchar la página
        subtitle.setWordWrap(True)

        self.main_layout.addWidget(heading)
        self.main_layout.addWidget(subtitle)
