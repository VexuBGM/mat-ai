"""PyQt6 user interface for the Matrix Calculator."""

from __future__ import annotations

from typing import Callable

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from . import engine


DARK_STYLESHEET = """
QWidget {
    background-color: #0f172a;
    color: #e2e8f0;
    font-family: "Segoe UI";
    font-size: 13px;
}
QMainWindow {
    background: qlineargradient(
        x1: 0, y1: 0, x2: 1, y2: 1,
        stop: 0 #0b1220,
        stop: 1 #111f36
    );
}
QGroupBox {
    border: 1px solid #334155;
    border-radius: 10px;
    margin-top: 10px;
    padding: 12px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: #93c5fd;
}
QLabel#titleLabel {
    font-size: 19px;
    font-weight: 700;
    color: #bfdbfe;
}
QLabel#statusLabel {
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 8px;
    background-color: #111827;
}
QPushButton {
    background-color: #1d4ed8;
    border: none;
    border-radius: 8px;
    padding: 8px 12px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #2563eb;
}
QPushButton:pressed {
    background-color: #1e40af;
}
QLineEdit, QSpinBox {
    background-color: #0b1220;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 6px;
}
QTableWidget {
    background-color: #0b1220;
    border: 1px solid #334155;
    border-radius: 8px;
    gridline-color: #334155;
}
QHeaderView::section {
    background-color: #1e293b;
    color: #cbd5e1;
    border: none;
    padding: 4px;
}
"""


class MatrixCalculatorWindow(QMainWindow):
    """Main matrix calculator UI window."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Matrix Calculator")
        self.resize(1280, 820)
        self.setStyleSheet(DARK_STYLESHEET)

        central = QWidget(self)
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(14, 14, 14, 14)
        root.setSpacing(12)

        title = QLabel("Matrix Calculator")
        title.setObjectName("titleLabel")
        subtitle = QLabel(
            "Define matrix sizes, enter values, and run linear algebra operations instantly."
        )
        subtitle.setStyleSheet("color: #94a3b8;")

        root.addWidget(title)
        root.addWidget(subtitle)

        matrix_row = QHBoxLayout()
        matrix_row.setSpacing(12)
        root.addLayout(matrix_row)

        self.matrix_a_rows, self.matrix_a_cols, self.matrix_a_table = self._create_matrix_panel(
            "Matrix A", "matrixATable"
        )
        self.matrix_b_rows, self.matrix_b_cols, self.matrix_b_table = self._create_matrix_panel(
            "Matrix B", "matrixBTable"
        )

        matrix_row.addWidget(self._wrap_panel("Matrix A", self.matrix_a_rows, self.matrix_a_cols, self.matrix_a_table))
        matrix_row.addWidget(self._wrap_panel("Matrix B", self.matrix_b_rows, self.matrix_b_cols, self.matrix_b_table))

        operations_layout = QHBoxLayout()
        operations_layout.setSpacing(12)
        root.addLayout(operations_layout)

        operations_layout.addWidget(self._build_single_matrix_controls())
        operations_layout.addWidget(self._build_two_matrix_controls())

        result_group = QGroupBox("Result")
        result_layout = QVBoxLayout(result_group)

        self.result_value_label = QLabel("Matrix result will appear below.")
        self.result_value_label.setObjectName("resultValueLabel")

        self.result_table = QTableWidget(1, 1)
        self.result_table.setObjectName("resultTable")
        self.result_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._configure_table(self.result_table)

        result_layout.addWidget(self.result_value_label)
        result_layout.addWidget(self.result_table)

        root.addWidget(result_group)

        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("statusLabel")
        root.addWidget(self.status_label)

    def _create_matrix_panel(self, title: str, table_name: str) -> tuple[QSpinBox, QSpinBox, QTableWidget]:
        rows_spin = QSpinBox()
        rows_spin.setRange(1, 8)
        rows_spin.setValue(2)
        rows_spin.setPrefix("Rows: ")

        cols_spin = QSpinBox()
        cols_spin.setRange(1, 8)
        cols_spin.setValue(2)
        cols_spin.setPrefix("Cols: ")

        table = QTableWidget(2, 2)
        table.setObjectName(table_name)
        self._configure_table(table)

        rows_spin.valueChanged.connect(lambda value: self._resize_table(table, value, cols_spin.value()))
        cols_spin.valueChanged.connect(lambda value: self._resize_table(table, rows_spin.value(), value))

        return rows_spin, cols_spin, table

    def _wrap_panel(
        self, title: str, rows_spin: QSpinBox, cols_spin: QSpinBox, table: QTableWidget
    ) -> QGroupBox:
        group = QGroupBox(title)
        layout = QVBoxLayout(group)
        dimension_row = QHBoxLayout()
        dimension_row.addWidget(rows_spin)
        dimension_row.addWidget(cols_spin)
        layout.addLayout(dimension_row)
        layout.addWidget(table)
        return group

    def _build_single_matrix_controls(self) -> QGroupBox:
        group = QGroupBox("Single-Matrix Operations (A)")
        layout = QGridLayout(group)

        self.transpose_button = self._create_button("Transpose", "transposeButton", self.on_transpose)
        self.determinant_button = self._create_button(
            "Determinant", "determinantButton", self.on_determinant
        )
        self.inverse_button = self._create_button("Inverse", "inverseButton", self.on_inverse)
        self.rank_button = self._create_button("Rank", "rankButton", self.on_rank)

        self.scalar_input = QLineEdit("2")
        self.scalar_input.setObjectName("scalarInput")
        self.scalar_input.setPlaceholderText("Scalar value")

        self.scalar_button = self._create_button(
            "Scalar Multiply", "scalarMultiplyButton", self.on_scalar_multiply
        )

        layout.addWidget(self.transpose_button, 0, 0)
        layout.addWidget(self.determinant_button, 0, 1)
        layout.addWidget(self.inverse_button, 1, 0)
        layout.addWidget(self.rank_button, 1, 1)
        layout.addWidget(self.scalar_input, 2, 0)
        layout.addWidget(self.scalar_button, 2, 1)

        return group

    def _build_two_matrix_controls(self) -> QGroupBox:
        group = QGroupBox("Two-Matrix Operations (A and B)")
        layout = QGridLayout(group)

        self.add_button = self._create_button("A + B", "addButton", self.on_add)
        self.subtract_button = self._create_button("A - B", "subtractButton", self.on_subtract)
        self.multiply_button = self._create_button("A x B", "multiplyButton", self.on_multiply)
        self.clear_button = self._create_button("Clear All", "clearButton", self.on_clear)

        layout.addWidget(self.add_button, 0, 0)
        layout.addWidget(self.subtract_button, 0, 1)
        layout.addWidget(self.multiply_button, 1, 0)
        layout.addWidget(self.clear_button, 1, 1)

        return group

    def _create_button(self, text: str, object_name: str, callback: Callable[[], None]) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName(object_name)
        button.clicked.connect(callback)
        return button

    def _configure_table(self, table: QTableWidget) -> None:
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

    def _resize_table(self, table: QTableWidget, rows: int, cols: int) -> None:
        table.setRowCount(rows)
        table.setColumnCount(cols)

    def _read_matrix(self, table: QTableWidget, matrix_name: str):
        values = []
        for r in range(table.rowCount()):
            row = []
            for c in range(table.columnCount()):
                item = table.item(r, c)
                text = item.text().strip() if item else ""
                if text == "":
                    row.append(0.0)
                    continue
                try:
                    row.append(float(text))
                except ValueError as exc:
                    raise engine.MatrixEngineError(
                        f"{matrix_name} has invalid number at row {r + 1}, column {c + 1}."
                    ) from exc
            values.append(row)
        return engine.to_matrix(values)

    def _write_matrix_result(self, matrix):
        self.result_value_label.setText("Matrix result")
        rows, cols = matrix.shape
        self.result_table.setRowCount(rows)
        self.result_table.setColumnCount(cols)

        for r in range(rows):
            for c in range(cols):
                value = matrix[r, c]
                item = QTableWidgetItem(self._format_number(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.result_table.setItem(r, c, item)

    def _write_scalar_result(self, label: str, value: float | int) -> None:
        self.result_value_label.setText(f"{label}: {self._format_number(float(value))}")
        self.result_table.setRowCount(1)
        self.result_table.setColumnCount(1)
        self.result_table.setItem(0, 0, QTableWidgetItem("N/A"))

    @staticmethod
    def _format_number(value: float) -> str:
        if abs(value) < 1e-12:
            value = 0.0
        rounded = round(float(value), 6)
        if rounded.is_integer():
            return str(int(rounded))
        return f"{rounded:.6f}".rstrip("0").rstrip(".")

    def show_error(self, message: str) -> None:
        self.status_label.setStyleSheet("color: #fca5a5;")
        self.status_label.setText(message)
        QMessageBox.critical(self, "Matrix Calculator Error", message)

    def show_success(self, message: str) -> None:
        self.status_label.setStyleSheet("color: #86efac;")
        self.status_label.setText(message)

    def on_transpose(self) -> None:
        self._run_matrix_a_operation(engine.transpose, "Transpose complete")

    def on_determinant(self) -> None:
        try:
            matrix_a = self._read_matrix(self.matrix_a_table, "Matrix A")
            value = engine.determinant(matrix_a)
            self._write_scalar_result("Determinant", value)
            self.show_success("Determinant calculated")
        except engine.MatrixEngineError as exc:
            self.show_error(str(exc))

    def on_inverse(self) -> None:
        self._run_matrix_a_operation(engine.inverse, "Inverse complete")

    def on_rank(self) -> None:
        try:
            matrix_a = self._read_matrix(self.matrix_a_table, "Matrix A")
            value = engine.rank(matrix_a)
            self._write_scalar_result("Rank", value)
            self.show_success("Rank calculated")
        except engine.MatrixEngineError as exc:
            self.show_error(str(exc))

    def on_scalar_multiply(self) -> None:
        try:
            matrix_a = self._read_matrix(self.matrix_a_table, "Matrix A")
            scalar = float(self.scalar_input.text().strip())
            result = engine.scalar_multiply(matrix_a, scalar)
            self._write_matrix_result(result)
            self.show_success("Scalar multiplication complete")
        except ValueError:
            self.show_error("Scalar value must be a valid number.")
        except engine.MatrixEngineError as exc:
            self.show_error(str(exc))

    def on_add(self) -> None:
        self._run_two_matrix_operation(engine.add, "Addition complete")

    def on_subtract(self) -> None:
        self._run_two_matrix_operation(engine.subtract, "Subtraction complete")

    def on_multiply(self) -> None:
        self._run_two_matrix_operation(engine.multiply, "Multiplication complete")

    def on_clear(self) -> None:
        self._clear_table(self.matrix_a_table)
        self._clear_table(self.matrix_b_table)
        self.result_table.clearContents()
        self.result_table.setRowCount(1)
        self.result_table.setColumnCount(1)
        self.result_table.setItem(0, 0, QTableWidgetItem("N/A"))
        self.result_value_label.setText("Matrix result will appear below.")
        self.show_success("All inputs and results cleared")

    def _clear_table(self, table: QTableWidget) -> None:
        for row in range(table.rowCount()):
            for col in range(table.columnCount()):
                table.setItem(row, col, QTableWidgetItem(""))

    def _run_matrix_a_operation(self, operation: Callable, success_message: str) -> None:
        try:
            matrix_a = self._read_matrix(self.matrix_a_table, "Matrix A")
            result = operation(matrix_a)
            self._write_matrix_result(result)
            self.show_success(success_message)
        except engine.MatrixEngineError as exc:
            self.show_error(str(exc))

    def _run_two_matrix_operation(self, operation: Callable, success_message: str) -> None:
        try:
            matrix_a = self._read_matrix(self.matrix_a_table, "Matrix A")
            matrix_b = self._read_matrix(self.matrix_b_table, "Matrix B")
            result = operation(matrix_a, matrix_b)
            self._write_matrix_result(result)
            self.show_success(success_message)
        except engine.MatrixEngineError as exc:
            self.show_error(str(exc))


