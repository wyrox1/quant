"""Run the minimal FastAPI backend."""

from __future__ import annotations

import sys
from pathlib import Path

import uvicorn

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))


def main() -> None:
    """Start the API development server."""

    uvicorn.run(
        "quant_system.api.app:create_app",
        host="127.0.0.1",
        port=8000,
        factory=True,
        reload=False,
    )


if __name__ == "__main__":
    main()
