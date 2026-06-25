"""Single-factor research utilities."""

from quant_system.factor_research.correlation import (
    calculate_factor_correlation,
    find_highly_correlated_factors,
)
from quant_system.factor_research.coverage import (
    calculate_factor_coverage,
    summarize_factor_coverage,
)
from quant_system.factor_research.forward_returns import calculate_forward_returns
from quant_system.factor_research.ic_analysis import calculate_ic, summarize_ic
from quant_system.factor_research.quantile_analysis import (
    calculate_quantile_returns,
    summarize_quantile_returns,
)
from quant_system.factor_research.report import (
    generate_factor_research_report,
    save_factor_research_report,
)
from quant_system.factor_research.schema import (
    COVERAGE_COLUMNS,
    FORWARD_RETURN_COLUMNS,
    IC_RESULT_COLUMNS,
    QUANTILE_RETURN_COLUMNS,
    FactorResearchSchemaError,
    validate_factor_coverage,
    validate_forward_returns,
    validate_ic_results,
    validate_quantile_returns,
)

__all__ = [
    "COVERAGE_COLUMNS",
    "FORWARD_RETURN_COLUMNS",
    "IC_RESULT_COLUMNS",
    "QUANTILE_RETURN_COLUMNS",
    "FactorResearchSchemaError",
    "calculate_factor_correlation",
    "calculate_factor_coverage",
    "calculate_forward_returns",
    "calculate_ic",
    "calculate_quantile_returns",
    "find_highly_correlated_factors",
    "generate_factor_research_report",
    "save_factor_research_report",
    "summarize_factor_coverage",
    "summarize_ic",
    "summarize_quantile_returns",
    "validate_factor_coverage",
    "validate_forward_returns",
    "validate_ic_results",
    "validate_quantile_returns",
]
