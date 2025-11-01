from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from ..services.fx_service import get_fx_rates_with_fallback
from ..utils.calculations import calculate_percentage_change, calculate_mean_rate, build_breakdown

router = APIRouter()


class BreakdownItem(BaseModel):
    date: str
    rate: float
    pct_change: Optional[float]


class SummaryResponse(BaseModel):
    start_date: str
    end_date: str
    start_rate: float
    end_rate: float
    mean_rate: float
    total_pct_change: float
    breakdown: Optional[List[BreakdownItem]] = None


@router.get("/summary", response_model=SummaryResponse)
async def get_summary(
    start: str = Query(..., description="Start date in YYYY-MM-DD format"),
    end: str = Query(..., description="End date in YYYY-MM-DD format"),
    breakdown: str = Query("none", description="Set to 'daily' for daily breakdown")
):
    """
    Get EUR->USD exchange rate summary with optional daily breakdown.

    Args:
        start: Start date (YYYY-MM-DD)
        end: End date (YYYY-MM-DD)
        breakdown: 'daily' for daily breakdown, 'none' otherwise

    Returns:
        Summary with start/end rates, mean, total change, and optional breakdown
    """
    # Validate date format
    try:
        start_dt = datetime.strptime(start, "%Y-%m-%d")
        end_dt = datetime.strptime(end, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid date format. Use YYYY-MM-DD")

    # Validate date range
    if start_dt > end_dt:
        raise HTTPException(status_code=400, detail="Start date must be before or equal to end date")

    # Fetch data with fallback
    data = await get_fx_rates_with_fallback(start, end)

    # Extract USD rates
    rates_dict = {}
    if "rates" in data:
        for date, currencies in data["rates"].items():
            if "USD" in currencies:
                rates_dict[date] = currencies["USD"]

    if not rates_dict:
        raise HTTPException(status_code=204, detail="No data available for the specified range")

    # Sort dates and get rates
    sorted_dates = sorted(rates_dict.keys())
    rates_list = [rates_dict[date] for date in sorted_dates]

    start_rate = rates_list[0]
    end_rate = rates_list[-1]
    mean_rate = calculate_mean_rate(rates_list)
    total_pct_change = calculate_percentage_change(start_rate, end_rate)

    # Build response
    response = {
        "start_date": sorted_dates[0],
        "end_date": sorted_dates[-1],
        "start_rate": start_rate,
        "end_rate": end_rate,
        "mean_rate": mean_rate,
        "total_pct_change": total_pct_change
    }

    # Add breakdown if requested
    if breakdown.lower() == "daily":
        response["breakdown"] = build_breakdown(rates_dict)

    return response
