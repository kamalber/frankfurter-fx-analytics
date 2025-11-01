from typing import List, Dict, Optional


def calculate_percentage_change(start_rate: float, end_rate: float) -> float:
    """Calculate percentage change between two rates."""
    if start_rate == 0:
        return 0.0
    return round(((end_rate - start_rate) / start_rate) * 100, 2)


def calculate_mean_rate(rates: List[float]) -> float:
    """Calculate average rate from list of rates."""
    if not rates:
        return 0.0
    return round(sum(rates) / len(rates), 2)


def build_breakdown(rates_data: Dict[str, float]) -> List[Dict[str, Optional[float]]]:
    """
    Build daily breakdown with percentage changes.

    Args:
        rates_data: Dictionary of {date: rate}

    Returns:
        List of dicts with date, rate, and pct_change
    """
    sorted_dates = sorted(rates_data.keys())
    breakdown = []
    prev_rate = None

    for date in sorted_dates:
        rate = rates_data[date]
        pct_change = None

        if prev_rate is not None:
            pct_change = calculate_percentage_change(prev_rate, rate)

        breakdown.append({
            "date": date,
            "rate": rate,
            "pct_change": pct_change
        })

        prev_rate = rate

    return breakdown
