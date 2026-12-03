"""Pytest hooks for generating current STL outputs before tests run."""

import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session", autouse=True)
def generate_models_before_tests() -> None:
    """Regenerate stacking tower toy models before tests run."""
    subprocess.run(
        [sys.executable, str(PROJECT_DIR / "generate_models.py")],
        cwd=PROJECT_DIR,
        check=True,
    )
