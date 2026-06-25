"""Provider interface for factor calculation."""

from __future__ import annotations

from typing import Protocol

import pandas as pd


class FactorProviderError(ValueError):
    """Raised when a provider cannot compute the requested factor."""


class FactorProvider(Protocol):
    """Common interface for custom and third-party factor providers."""

    name: str

    def compute(
        self,
        bars: pd.DataFrame,
        factors: list[str],
        params: dict[str, dict] | None = None,
    ) -> pd.DataFrame:
        """Compute requested factors and return a standard long-form factor frame."""
