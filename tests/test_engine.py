import numpy as np
import pytest

from src import engine


def test_to_matrix_rejects_non_2d_input():
    with pytest.raises(engine.MatrixEngineError):
        engine.to_matrix([1, 2, 3])


def test_transpose():
    matrix = engine.to_matrix([[1, 2], [3, 4]])
    result = engine.transpose(matrix)
    assert np.array_equal(result, np.array([[1, 3], [2, 4]], dtype=float))


def test_determinant_square_matrix():
    matrix = engine.to_matrix([[1, 2], [3, 4]])
    result = engine.determinant(matrix)
    assert result == pytest.approx(-2.0)


def test_inverse_of_singular_matrix_raises():
    matrix = engine.to_matrix([[1, 2], [2, 4]])
    with pytest.raises(engine.MatrixEngineError):
        engine.inverse(matrix)


def test_rank():
    matrix = engine.to_matrix([[1, 2], [2, 4]])
    assert engine.rank(matrix) == 1


def test_scalar_multiply():
    matrix = engine.to_matrix([[1, -2], [0.5, 4]])
    result = engine.scalar_multiply(matrix, 2)
    expected = np.array([[2, -4], [1, 8]], dtype=float)
    assert np.array_equal(result, expected)


def test_add_shape_validation():
    a = engine.to_matrix([[1, 2]])
    b = engine.to_matrix([[1, 2], [3, 4]])
    with pytest.raises(engine.MatrixEngineError):
        engine.add(a, b)


def test_multiply():
    a = engine.to_matrix([[1, 2, 3], [4, 5, 6]])
    b = engine.to_matrix([[7, 8], [9, 10], [11, 12]])
    result = engine.multiply(a, b)
    expected = np.array([[58, 64], [139, 154]], dtype=float)
    assert np.array_equal(result, expected)


def test_multiply_dimension_mismatch():
    a = engine.to_matrix([[1, 2], [3, 4]])
    b = engine.to_matrix([[5, 6, 7]])
    with pytest.raises(engine.MatrixEngineError):
        engine.multiply(a, b)
def test_to_matrix_empty_raises():
    with pytest.raises(engine.MatrixEngineError):
        engine.to_matrix([[]])


def test_determinant_zero_returns_zero():
    matrix = engine.to_matrix([[1, 1], [1, 1]])
    result = engine.determinant(matrix)
    assert result == 0.0


def test_inverse_non_singular():
    matrix = engine.to_matrix([[1, 2], [3, 4]])
    result = engine.inverse(matrix)
    expected = np.array([[-2.0, 1.0], [1.5, -0.5]])
    assert np.allclose(result, expected)


def test_subtract():
    a = engine.to_matrix([[1, 2], [3, 4]])
    b = engine.to_matrix([[5, 6], [7, 8]])
    result = engine.subtract(a, b)
    expected = np.array([[-4, -4], [-4, -4]])
    assert np.array_equal(result, expected)


def test_subtract_shape_validation():
    a = engine.to_matrix([[1, 2]])
    b = engine.to_matrix([[1, 2], [3, 4]])
    with pytest.raises(engine.MatrixEngineError):
        engine.subtract(a, b)


def test_determinant_non_square_raises():
    matrix = engine.to_matrix([[1, 2, 3], [4, 5, 6]])  # 2x3
    with pytest.raises(engine.MatrixEngineError):
        engine.determinant(matrix)


def test_inverse_non_square_raises():
    matrix = engine.to_matrix([[1, 2, 3], [4, 5, 6]])  # 2x3
    with pytest.raises(engine.MatrixEngineError):
        engine.inverse(matrix)
