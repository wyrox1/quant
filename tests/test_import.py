from __future__ import annotations

import subprocess
import sys
import os
from pathlib import Path

import quant_system


def test_package_imports() -> None:
    """The package should be importable from the src layout during tests."""

    assert quant_system.__version__ == "0.1.0"


def test_module_entrypoint_runs() -> None:
    """The minimal module entry point should run without touching data or APIs."""

    src_path = Path(__file__).resolve().parents[1] / "src"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(src_path)
    result = subprocess.run(
        [sys.executable, "-m", "quant_system.main"],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )

    assert "Stage 15: configuration-driven experiments available" in result.stdout
    assert "StrategyConfig" in result.stdout
