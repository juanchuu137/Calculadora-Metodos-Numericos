
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFrame
)


class MethodPage(QWidget):

    def __init__(self, title, description):
        super().__init__()

        self.setup_ui(title, description)

    def setup_ui(self, title, description):

        self.main_layout = QVBoxLayout(self)
        layout = self.main_layout
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(15)

        heading = QLabel(title)
        heading.setObjectName("pageTitle")

        subtitle = QLabel(description)
        subtitle.setObjectName("pageSubtitle")

        placeholder = QFrame()
        placeholder.setObjectName("contentPanel")

        panel_layout = QVBoxLayout(placeholder)

        message = QLabel(
            "Aquí construiremos el formulario y los parámetros "
            "del método."
        )
        message.setObjectName("placeholderText")

        layout.addWidget(heading)
        layout.addWidget(subtitle)
