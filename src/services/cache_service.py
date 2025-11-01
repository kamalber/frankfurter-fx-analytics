import json
import logging
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)


def load_fallback_data() -> Dict[str, Any]:
    """Load fallback data from local sample_fx.json file."""
    fallback_path = Path(__file__).parent.parent / "data" / "sample_fx.json"

    try:
        with open(fallback_path, "r") as f:
            data = json.load(f)
            logger.info("Loaded fallback data from local cache")
            return data
    except FileNotFoundError:
        logger.error(f"Fallback file not found: {fallback_path}")
        raise
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in fallback file: {e}")
        raise
