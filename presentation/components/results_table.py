from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHeaderView, QTableWidget, QTableWidgetItem


class ResultsTable(QTableWidget):
    """Tabla de solo lectura para mostrar el historial de iteraciones.

    La primera columna (k) es angosta; las demás comparten el ancho por igual.
    Muestra hasta MAX_VISIBLE_ROWS filas y el resto con scroll interno.
    """

    ROW_HEIGHT = 30
    HEADER_HEIGHT = 34
    MAX_VISIBLE_ROWS = 12
    FIRST_COLUMN_WIDTH = 60
    MIN_COLUMN_WIDTH = 100

    def __init__(self):
        super().__init__()

        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(self.ROW_HEIGHT)

        header = self.horizontalHeader()
        header.setFixedHeight(self.HEADER_HEIGHT)
        header.setMinimumSectionSize(1)
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)

        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self.hide()

    def show_rows(self, headers, rows):
        """Llena la tabla. `rows` es una lista de listas de textos."""
        self.clear()
        self.setColumnCount(len(headers))
        self.setRowCount(len(rows))
        self.setHorizontalHeaderLabels(headers)

        for r, row in enumerate(rows):
            for c, text in enumerate(row):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.setItem(r, c, item)

        self.show()
        self.scrollToTop()
        self.distribute_columns()
        self.adjust_height()

    def distribute_columns(self):
        """Columnas de datos del mismo ancho (mínimo MIN_COLUMN_WIDTH)."""
        columns = self.columnCount()

        if columns == 0:
            return

        header = self.horizontalHeader()
        header.resizeSection(0, self.FIRST_COLUMN_WIDTH)

        data_columns = columns - 1

        if data_columns == 0:
            return

        available = self.viewport().width() - self.FIRST_COLUMN_WIDTH
        width, remainder = divmod(max(available, 0), data_columns)

        # El resto de píxeles se reparte de a uno para que queden parejas
        for c in range(1, columns):
            extra = 1 if (c - 1) < remainder and width >= self.MIN_COLUMN_WIDTH else 0
            header.resizeSection(c, max(width, self.MIN_COLUMN_WIDTH) + extra)

    def adjust_height(self):
        """Altura según las filas visibles, reservando espacio para el scroll horizontal."""
        rows = self.rowCount()
        columns = self.columnCount()

        if columns == 0:
            return

        frame = 2 * self.frameWidth()
        visible_rows = min(rows, self.MAX_VISIBLE_ROWS)

        scrollbar_width = (
            self.verticalScrollBar().sizeHint().width()
            if rows > self.MAX_VISIBLE_ROWS
            else 0
        )
        viewport_width = self.width() - frame - scrollbar_width

        needed_width = (
            self.FIRST_COLUMN_WIDTH + (columns - 1) * self.MIN_COLUMN_WIDTH
        )
        extra = (
            self.horizontalScrollBar().sizeHint().height()
            if needed_width > viewport_width
            else 0
        )

        self.setFixedHeight(
            self.HEADER_HEIGHT + visible_rows * self.ROW_HEIGHT + frame + extra
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.distribute_columns()
        self.adjust_height()
