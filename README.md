# Matrix Calculator (PyQt6 + NumPy)

A desktop matrix calculator with a modern dark UI, NumPy-powered math engine, and automated tests for both logic and UI behavior.

## Project structure

```text
matrix_calc/
|-- src/
|   |-- __init__.py
|   |-- main.py
|   |-- ui.py
|   `-- engine.py
|-- tests/
|   |-- __init__.py
|   |-- test_engine.py
|   `-- test_ui.py
|-- requirements.txt
`-- README.md
```

## Setup

```powershell
cd c:\Matrix-calc
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run app

```powershell
python -m src.main
```

## Run tests

```powershell
pytest -q
```

## Features

- Dynamic matrix dimensions for A and B (1..8 rows/columns)
- Single-matrix operations on A: transpose, determinant, inverse, rank, scalar multiply
- Two-matrix operations: add, subtract, multiply
- Friendly error popups and status messages for invalid input and invalid operations
- Pytest unit tests plus pytest-qt GUI tests
