import pytest
from httpx import AsyncClient
from src.main import app
from src.utils.calculations import calculate_percentage_change, calculate_mean_rate, build_breakdown


# Unit tests for calculations
def test_calculate_percentage_change():
    """Test percentage change calculation."""
    assert calculate_percentage_change(1.0, 1.1) == 10.0
    assert calculate_percentage_change(1.08, 1.10) == 1.85
    assert calculate_percentage_change(0, 1.0) == 0.0


def test_calculate_mean_rate():
    """Test mean rate calculation."""
    assert calculate_mean_rate([1.0, 2.0, 3.0]) == 2.0
    assert calculate_mean_rate([1.08, 1.09, 1.10]) == 1.09
    assert calculate_mean_rate([]) == 0.0


def test_build_breakdown():
    """Test daily breakdown generation."""
    rates_data = {
        "2025-07-01": 1.08,
        "2025-07-02": 1.09,
        "2025-07-03": 1.10
    }

    breakdown = build_breakdown(rates_data)

    assert len(breakdown) == 3
    assert breakdown[0]["date"] == "2025-07-01"
    assert breakdown[0]["rate"] == 1.08
    assert breakdown[0]["pct_change"] is None
    assert breakdown[1]["pct_change"] == 0.93
    assert breakdown[2]["pct_change"] == 0.92


# Integration tests
@pytest.mark.asyncio
async def test_health_endpoint():
    """Test health check endpoint."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_summary_endpoint_invalid_date_format():
    """Test summary with invalid date format."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/summary?start=2025-13-01&end=2025-07-03")

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_summary_endpoint_start_after_end():
    """Test summary with start date after end date."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/summary?start=2025-07-03&end=2025-07-01")

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_summary_endpoint_with_fallback():
    """Test summary endpoint using fallback data."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/summary?start=2025-07-01&end=2025-07-03")

    assert response.status_code in [200, 204]

    if response.status_code == 200:
        data = response.json()
        assert "start_rate" in data
        assert "end_rate" in data
        assert "mean_rate" in data
        assert "total_pct_change" in data


@pytest.mark.asyncio
async def test_summary_endpoint_with_daily_breakdown():
    """Test summary endpoint with daily breakdown."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/summary?start=2025-07-01&end=2025-07-03&breakdown=daily")

    assert response.status_code in [200, 204]

    if response.status_code == 200:
        data = response.json()
        assert "breakdown" in data
        assert isinstance(data["breakdown"], list)
