import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTableWidgetItem

from src.ui import MatrixCalculatorWindow


@pytest.fixture
def window(qtbot):
    calc = MatrixCalculatorWindow()
    qtbot.addWidget(calc)
    calc.show()
    return calc


def set_table_values(table, values):
    table.setRowCount(len(values))
    table.setColumnCount(len(values[0]))
    for row_index, row_values in enumerate(values):
        for col_index, value in enumerate(row_values):
            table.setItem(row_index, col_index, QTableWidgetItem(str(value)))


def table_to_float_matrix(table):
    output = []
    for row in range(table.rowCount()):
        output_row = []
        for col in range(table.columnCount()):
            item = table.item(row, col)
            output_row.append(float(item.text()))
        output.append(output_row)
    return output


def test_add_button_produces_expected_result(window, qtbot):
    set_table_values(window.matrix_a_table, [[1, 2], [3, 4]])
    set_table_values(window.matrix_b_table, [[5, 6], [7, 8]])

    qtbot.mouseClick(window.add_button, Qt.MouseButton.LeftButton)

    assert table_to_float_matrix(window.result_table) == [[6.0, 8.0], [10.0, 12.0]]
    assert "Addition complete" in window.status_label.text()


def test_determinant_button_updates_result_label(window, qtbot):
    set_table_values(window.matrix_a_table, [[1, 2], [3, 4]])

    qtbot.mouseClick(window.determinant_button, Qt.MouseButton.LeftButton)

    assert "Determinant" in window.result_value_label.text()
    assert "-2" in window.result_value_label.text()


def test_invalid_multiplication_shows_error(window, qtbot, monkeypatch):
    set_table_values(window.matrix_a_table, [[1, 2, 3], [4, 5, 6]])
    set_table_values(window.matrix_b_table, [[7, 8], [9, 10]])

    recorded = {"message": ""}

    def fake_show_error(message: str):
        recorded["message"] = message

    monkeypatch.setattr(window, "show_error", fake_show_error)

    qtbot.mouseClick(window.multiply_button, Qt.MouseButton.LeftButton)

    assert "requires columns of A to equal rows of B" in recorded["message"]
