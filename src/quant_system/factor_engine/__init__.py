"""Factor engine for computing research signals from standardized bars."""

from quant_system.factor_engine.pipeline import FactorPipeline
from quant_system.factor_engine.registry import FactorRegistry, FactorSpec, create_default_registry
from quant_system.factor_engine.schema import FACTOR_COLUMNS, FactorValidationError, validate_factor_frame

__all__ = [
    "FACTOR_COLUMNS",
    "FactorPipeline",
    "FactorRegistry",
    "FactorSpec",
    "FactorValidationError",
    "create_default_registry",
    "validate_factor_frame",
]
