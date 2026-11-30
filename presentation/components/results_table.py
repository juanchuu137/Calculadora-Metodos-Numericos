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
    CELL_PADDING = 28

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

        # Ancho que necesita el contenido de cada columna
        self.content_widths = []

        self.hide()

    def measure_columns(self, headers, rows):
        """Calcula el ancho que necesita cada columna para verse completa."""
        cell_metrics = self.fontMetrics()
        header_metrics = self.horizontalHeader().fontMetrics()

        widths = []
        for c, header in enumerate(headers):
            width = header_metrics.horizontalAdvance(header)

            for row in rows:
                width = max(width, cell_metrics.horizontalAdvance(row[c]))

            widths.append(width + self.CELL_PADDING)

        return widths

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

        self.content_widths = self.measure_columns(headers, rows)

        self.show()
        self.scrollToTop()
        self.distribute_columns()
        self.adjust_height()

    def data_column_widths(self):
        """Ancho mínimo de cada columna de datos (todas menos la primera)."""
        return [
            max(self.MIN_COLUMN_WIDTH, width)
            for width in self.content_widths[1:]
        ]

    def distribute_columns(self):
        """Cada columna recibe lo que necesita; el espacio sobrante se reparte igual."""
        columns = self.columnCount()

        if columns == 0 or len(self.content_widths) != columns:
            return

        header = self.horizontalHeader()
        header.resizeSection(0, self.FIRST_COLUMN_WIDTH)

        needs = self.data_column_widths()

        if not needs:
            return

        available = self.viewport().width() - self.FIRST_COLUMN_WIDTH
        extra = max(available - sum(needs), 0)
        share, remainder = divmod(extra, len(needs))

        for i, need in enumerate(needs):
            bonus = share + (1 if i < remainder else 0)
            header.resizeSection(i + 1, need + bonus)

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

        needed_width = self.FIRST_COLUMN_WIDTH + sum(self.data_column_widths())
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
