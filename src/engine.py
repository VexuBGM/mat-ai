"""NumPy-based matrix calculation engine."""

from __future__ import annotations

from typing import Iterable

import numpy as np


class MatrixEngineError(ValueError):
    """Raised when a matrix operation fails validation."""


def to_matrix(values: Iterable[Iterable[float]]) -> np.ndarray:
    """Convert nested iterables to a 2D NumPy float matrix with validation."""
    array = np.array(values, dtype=float)
    if array.ndim != 2:
        raise MatrixEngineError("Input must be a 2-dimensional matrix.")
    if array.size == 0:
        raise MatrixEngineError("Matrix cannot be empty.")
    return array


def transpose(matrix: np.ndarray) -> np.ndarray:
    return matrix.T


def determinant(matrix: np.ndarray) -> float:
    _ensure_square(matrix, "determinant")
    det = float(np.linalg.det(matrix))
    if np.isclose(det, 0.0):
        return 0.0
    return det


def inverse(matrix: np.ndarray) -> np.ndarray:
    _ensure_square(matrix, "inverse")
    det = np.linalg.det(matrix)
    if np.isclose(det, 0.0):
        raise MatrixEngineError("Matrix is singular and cannot be inverted.")
    return np.linalg.inv(matrix)


def rank(matrix: np.ndarray) -> int:
    return int(np.linalg.matrix_rank(matrix))


def scalar_multiply(matrix: np.ndarray, scalar: float) -> np.ndarray:
    return matrix * scalar


def add(matrix_a: np.ndarray, matrix_b: np.ndarray) -> np.ndarray:
    _ensure_same_shape(matrix_a, matrix_b, "addition")
    return matrix_a + matrix_b


def subtract(matrix_a: np.ndarray, matrix_b: np.ndarray) -> np.ndarray:
    _ensure_same_shape(matrix_a, matrix_b, "subtraction")
    return matrix_a - matrix_b


def multiply(matrix_a: np.ndarray, matrix_b: np.ndarray) -> np.ndarray:
    if matrix_a.shape[1] != matrix_b.shape[0]:
        raise MatrixEngineError(
            "Matrix multiplication requires columns of A to equal rows of B."
        )
    return matrix_a @ matrix_b


def _ensure_square(matrix: np.ndarray, operation: str) -> None:
    if matrix.shape[0] != matrix.shape[1]:
        raise MatrixEngineError(
            f"Matrix must be square for {operation}. Got shape {matrix.shape}."
        )


def _ensure_same_shape(matrix_a: np.ndarray, matrix_b: np.ndarray, operation: str) -> None:
    if matrix_a.shape != matrix_b.shape:
        raise MatrixEngineError(
            f"Matrix {operation} requires equal shapes. "
            f"Got {matrix_a.shape} and {matrix_b.shape}."
        )
