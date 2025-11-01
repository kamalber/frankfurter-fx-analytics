import httpx
import logging
from typing import Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from .cache_service import load_fallback_data

logger = logging.getLogger(__name__)

BASE_URL = "https://api.frankfurter.app"
TIMEOUT = 5.0


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException)),
    reraise=True
)
async def fetch_fx_rates(start_date: str, end_date: str) -> Dict[str, Any]:
    """
    Fetch EUR->USD exchange rates from Frankfurter API with retry logic.

    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format

    Returns:
        Dictionary with rate data

    Raises:
        httpx.HTTPError: If all retry attempts fail
    """
    url = f"{BASE_URL}/{start_date}..{end_date}"
    params = {"from": "EUR", "to": "USD"}

    logger.info(f"Fetching FX rates: {start_date} to {end_date}")

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        logger.info(f"Successfully fetched data from Frankfurter API")
        return data


async def get_fx_rates_with_fallback(start_date: str, end_date: str) -> Dict[str, Any]:
    """
    Fetch FX rates with automatic fallback to local cache on failure.

    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format

    Returns:
        Dictionary with rate data from API or fallback
    """
    try:
        return await fetch_fx_rates(start_date, end_date)
    except (httpx.HTTPError, httpx.TimeoutException) as e:
        logger.warning(f"API request failed after retries: {e}. Using fallback data.")
        return load_fallback_data()
