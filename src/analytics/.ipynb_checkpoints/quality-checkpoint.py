"""Quality score calculation utilities.

This module provides functions for calculating composite quality scores
based on key financial performance metrics.
"""

def composite_quality_score(roe, debt, interest_coverage):
    """Calculate the composite quality score."""

    score = 0

    if roe is not None and roe > 15:
        score += 1

    if debt is not None and debt < 1:
        score += 1

    if interest_coverage is not None and interest_coverage > 3:
        score += 1

    return score
