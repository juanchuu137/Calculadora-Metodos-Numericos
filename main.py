
import sys

from pathlib import Path
from PySide6.QtWidgets import QApplication

from presentation.windows.main_window import MainWindow


def main():

    app = QApplication(sys.argv)

    # Cargar estilos
    style_path = (
        Path(__file__).parent
        / "presentation"
        / "styles"
        / "theme.qss"
    )

    with open(style_path, "r", encoding="utf-8") as file:
        app.setStyleSheet(file.read())

    # Crear ventana principal
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
