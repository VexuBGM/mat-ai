import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTableWidgetItem

from src.ui import MatrixCalculatorWindow
from src import engine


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

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTableWidgetItem, QMessageBox
from unittest.mock import patch

from src.ui import MatrixCalculatorWindow
from src import engine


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
            output_row.append(float(item.text()) if item and item.text() else 0.0)
        output.append(output_row)
    return output


def test_transpose_button_updates_result_table(window, qtbot):
    set_table_values(window.matrix_a_table, [[1, 2], [3, 4]])
    qtbot.mouseClick(window.transpose_button, Qt.MouseButton.LeftButton)
    assert table_to_float_matrix(window.result_table) == [[1.0, 3.0], [2.0, 4.0]]
    assert "Transpose complete" in window.status_label.text()


def test_determinant_button_shows_result_in_label(window, qtbot):
    set_table_values(window.matrix_a_table, [[1, 2], [3, 4]])
    qtbot.mouseClick(window.determinant_button, Qt.MouseButton.LeftButton)
    assert "Determinant:" in window.result_value_label.text()
    assert "-2" in window.result_value_label.text()
    assert window.result_table.rowCount() == 1
    assert window.result_table.columnCount() == 1
    assert window.result_table.item(0, 0).text() == "N/A"


def test_inverse_button_updates_result_table(window, qtbot):
    set_table_values(window.matrix_a_table, [[1, 2], [3, 4]])
    qtbot.mouseClick(window.inverse_button, Qt.MouseButton.LeftButton)
    # Expected inverse of [[1,2],[3,4]] is [[-2, 1], [1.5, -0.5]]
    result = table_to_float_matrix(window.result_table)
    assert abs(result[0][0] - (-2.0)) < 0.001
    assert abs(result[0][1] - 1.0) < 0.001
    assert abs(result[1][0] - 1.5) < 0.001
    assert abs(result[1][1] - (-0.5)) < 0.001
    assert "Inverse complete" in window.status_label.text()


def test_rank_button_shows_result_in_label(window, qtbot):
    set_table_values(window.matrix_a_table, [[1, 2], [2, 4]])  # rank 1
    qtbot.mouseClick(window.rank_button, Qt.MouseButton.LeftButton)
    assert "Rank:" in window.result_value_label.text()
    assert "1" in window.result_value_label.text()
    assert window.result_table.rowCount() == 1
    assert window.result_table.columnCount() == 1
    assert window.result_table.item(0, 0).text() == "N/A"


def test_scalar_multiply_button_updates_result_table(window, qtbot):
    set_table_values(window.matrix_a_table, [[1, 2], [3, 4]])
    window.scalar_input.setText("3")
    qtbot.mouseClick(window.scalar_button, Qt.MouseButton.LeftButton)
    assert table_to_float_matrix(window.result_table) == [[3.0, 6.0], [9.0, 12.0]]
    assert "Scalar multiplication complete" in window.status_label.text()


def test_subtract_button_produces_expected_result(window, qtbot):
    set_table_values(window.matrix_a_table, [[5, 6], [7, 8]])
    set_table_values(window.matrix_b_table, [[1, 2], [3, 4]])
    qtbot.mouseClick(window.subtract_button, Qt.MouseButton.LeftButton)
    assert table_to_float_matrix(window.result_table) == [[4.0, 4.0], [4.0, 4.0]]
    assert "Subtraction complete" in window.status_label.text()


def test_clear_button_resets_everything(window, qtbot):
    # Set some values first
    set_table_values(window.matrix_a_table, [[1, 2], [3, 4]])
    set_table_values(window.matrix_b_table, [[5, 6], [7, 8]])
    window.scalar_input.setText("5")
    # Trigger an operation to have something in result
    qtbot.mouseClick(window.add_button, Qt.MouseButton.LeftButton)
    assert window.result_table.rowCount() == 2
    assert window.result_table.columnCount() == 2
    
    # Now clear
    qtbot.mouseClick(window.clear_button, Qt.MouseButton.LeftButton)
    # Check tables are cleared (empty strings)
    for row in range(window.matrix_a_table.rowCount()):
        for col in range(window.matrix_a_table.columnCount()):
            assert window.matrix_a_table.item(row, col).text() == ""
    for row in range(window.matrix_b_table.rowCount()):
        for col in range(window.matrix_b_table.columnCount()):
            assert window.matrix_b_table.item(row, col).text() == ""
    # Result table reset to 1x1 with N/A
    assert window.result_table.rowCount() == 1
    assert window.result_table.columnCount() == 1
    assert window.result_table.item(0, 0).text() == "N/A"
    assert window.result_value_label.text() == "Matrix result will appear below."
    assert "All inputs and results cleared" in window.status_label.text()


def test_format_number_edge_cases(window):
    # Test very small numbers (treated as zero)
    assert window._format_number(1e-13) == "0"
    # Test regular float
    assert window._format_number(3.14159) == "3.14159"
    # Test integer float
    assert window._format_number(5.0) == "5"
    # Test negative numbers
    assert window._format_number(-2.5) == "-2.5"
    # Test zero
    assert window._format_number(0.0) == "0"


def test_read_matrix_with_invalid_input_shows_error(window, qtbot, monkeypatch):
    set_table_values(window.matrix_a_table, [[1, 2], ["abc", 4]])
    recorded = {}
    
    def fake_show_error(message):
        recorded["message"] = message
    
    monkeypatch.setattr(window, "show_error", fake_show_error)
    qtbot.mouseClick(window.transpose_button, Qt.MouseButton.LeftButton)
    
    assert "invalid number" in recorded["message"]
    assert "Matrix A" in recorded["message"]


def test_read_matrix_with_empty_cells_treated_as_zero(window, qtbot):
    # Set some values, leave some empty (should become 0)
    window.matrix_a_table.setItem(0, 0, QTableWidgetItem("1"))
    window.matrix_a_table.setItem(0, 1, QTableWidgetItem(""))  # empty
    window.matrix_a_table.setItem(1, 0, QTableWidgetItem(""))  # empty
    window.matrix_a_table.setItem(1, 1, QTableWidgetItem("4"))
    
    matrix = window._read_matrix(window.matrix_a_table, "Matrix A")
    # Should be [[1, 0], [0, 4]]
    expected = [[1.0, 0.0], [0.0, 4.0]]
    for i in range(2):
        for j in range(2):
            assert matrix[i, j] == expected[i][j]


def test_show_error_and_success_methods(window):
    # Test show_error
    window.show_error("Test error message")
    assert window.status_label.text() == "Test error message"
    assert window.status_label.styleSheet() == "color: #fca5a5;"
    
    # Test show_success
    window.show_success("Test success message")
    assert window.status_label.text() == "Test success message"
    assert window.status_label.styleSheet() == "color: #86efac;"


def test_operations_with_non_square_matrices_for_determinant_and_inverse(window, qtbot):
    # Test determinant with non-square matrix
    set_table_values(window.matrix_a_table, [[1, 2, 3], [4, 5, 6]])  # 2x3
    qtbot.mouseClick(window.determinant_button, Qt.MouseButton.LeftButton)
    assert "Matrix must be square for determinant" in window.status_label.text()
    
    # Test inverse with non-square matrix
    set_table_values(window.matrix_a_table, [[1, 2, 3], [4, 5, 6]])  # 2x3
    qtbot.mouseClick(window.inverse_button, Qt.MouseButton.LeftButton)
    assert "Matrix must be square for inverse" in window.status_label.text()


def test_operations_with_mismatched_shapes_for_add_subtract(window, qtbot):
    # Test add with mismatched shapes
    set_table_values(window.matrix_a_table, [[1, 2]])  # 1x2
    set_table_values(window.matrix_b_table, [[1, 2], [3, 4]])  # 2x2
    qtbot.mouseClick(window.add_button, Qt.MouseButton.LeftButton)
    assert "Matrix addition requires equal shapes" in window.status_label.text()
    
    # Test subtract with mismatched shapes
    set_table_values(window.matrix_a_table, [[1, 2]])  # 1x2
    set_table_values(window.matrix_b_table, [[1, 2], [3, 4]])  # 2x2
    qtbot.mouseClick(window.subtract_button, Qt.MouseButton.LeftButton)
    assert "Matrix subtraction requires equal shapes" in window.status_label.text()


def test_scalar_multiply_with_invalid_scalar(window, qtbot):
    set_table_values(window.matrix_a_table, [[1, 2], [3, 4]])
    window.scalar_input.setText("not_a_number")
    qtbot.mouseClick(window.scalar_button, Qt.MouseButton.LeftButton)
    assert "Scalar value must be a valid number." in window.status_label.text()


# Replace the failing test with a corrected version

def test_resize_table_called_when_spinbox_changed(window, qtbot):
    # Test that changing spinbox values calls _resize_table
    initial_rows = window.matrix_a_table.rowCount()
    initial_cols = window.matrix_a_table.columnCount()
    
    # Change rows spinbox
    window.matrix_a_rows.setValue(5)
    assert window.matrix_a_table.rowCount() == 5
    assert window.matrix_a_table.columnCount() == initial_cols  # cols unchanged
    
    # Change cols spinbox
    window.matrix_a_cols.setValue(3)
    assert window.matrix_a_table.rowCount() == 5  # rows unchanged
    assert window.matrix_a_table.columnCount() == 3



def test_rank_non_square_shows_error(window, qtbot, monkeypatch):
    # Mock engine.rank to raise an error for non-square matrix
    def mock_rank(matrix):
        raise engine.MatrixEngineError("Matrix must be square for rank")
    monkeypatch.setattr(engine, "rank", mock_rank)
    set_table_values(window.matrix_a_table, [[1, 2, 3], [4, 5, 6]])  # 2x3
    qtbot.mouseClick(window.rank_button, Qt.MouseButton.LeftButton)
    assert "Matrix must be square for rank" in window.status_label.text()



def test_scalar_multiply_engine_error_shows_error(window, qtbot, monkeypatch):
    # Mock engine.scalar_multiply to raise an error
    def mock_scalar_multiply(matrix, scalar):
        raise engine.MatrixEngineError("Test scalar multiply error")
    monkeypatch.setattr(engine, "scalar_multiply", mock_scalar_multiply)
    set_table_values(window.matrix_a_table, [[1, 2], [3, 4]])
    window.scalar_input.setText("2")
    qtbot.mouseClick(window.scalar_button, Qt.MouseButton.LeftButton)
    assert "Test scalar multiply error" in window.status_label.text()
    assert "Test scalar multiply error" in window.status_label.text()
