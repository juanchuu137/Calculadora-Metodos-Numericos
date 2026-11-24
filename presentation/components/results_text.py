import math

import numpy as np
from PySide6.QtWidgets import QTextEdit


def format_array(array):
    """Formatea un arreglo de numpy sin cortes de línea."""
    return np.array2string(
        array, precision=4, suppress_small=True, max_line_width=1000
    )


class ResultsText(QTextEdit):
    """Cuadro de texto de solo lectura, monoespaciado y de altura automática.

    La altura se ajusta midiendo el documento, así que el contenido se ve
    completo sin scroll vertical interno: la página que lo contiene es la que
    se desplaza.
    """

    EMPTY_HEIGHT = 90

    # Padding vertical total (arriba + abajo) definido para #resultsText en theme.qss
    PADDING = 16

    def __init__(self, placeholder="Los resultados aparecerán aquí."):
        super().__init__()

        self.setObjectName("resultsText")
        self.setReadOnly(True)
        self.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self.setPlaceholderText(placeholder)
        self.setFixedHeight(self.EMPTY_HEIGHT)

    def show_text(self, text):
        """Muestra el texto y ajusta la altura para que se vea completo."""
        self.setPlainText(text)
        self.adjust_height()

    def clear_text(self):
        self.clear()
        self.adjust_height()

    def adjust_height(self):
        document = self.document()

        if document.isEmpty():
            self.setFixedHeight(self.EMPTY_HEIGHT)
            return

        height = document.size().height() + 2 * self.frameWidth() + self.PADDING

        # Espacio para la barra horizontal si alguna línea no cabe
        if document.idealWidth() > self.viewport().width():
            height += self.horizontalScrollBar().sizeHint().height()

        self.setFixedHeight(math.ceil(height))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.adjust_height()
