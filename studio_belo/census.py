"""Client helpers for the US Census Bureau APIs."""

from __future__ import annotations

import json
import os
from typing import Dict, Iterable, List, Optional
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .models import CensusFeature, Coordinate

CENSUS_BASE_URL = "https://api.census.gov/data"
CENSUS_DEFAULT_DATASET = "ACSDP5Y2022"  # 5-year ACS dataset
CENSUS_DEFAULT_FIELDS = {
    "NAME": "name",
    "DP05_0001E": "total_population",
    "DP05_0001PE": "population_density",
    "DP03_0062E": "median_income",
    "INTPTLAT": "latitude",
    "INTPTLON": "longitude",
}

class CensusApiError(RuntimeError):
    """Raised when the Census API returns an error response."""


def _require_api_key(api_key: Optional[str]) -> str:
    api_key = api_key or os.getenv("CENSUS_API_KEY")
    if not api_key:
        raise CensusApiError(
            "A Census API key is required. Provide it via the ``CENSUS_API_KEY`` environment "
            "variable or pass it explicitly."
        )
    return api_key


def fetch_demographics(
    *,
    geography: str,
    region: str,
    dataset: str = CENSUS_DEFAULT_DATASET,
    fields: Optional[Iterable[str]] = None,
    api_key: Optional[str] = None,
) -> List[CensusFeature]:
    """Fetch demographic features for the requested geography."""

    api_key = _require_api_key(api_key)
    fields = list(fields) if fields else list(CENSUS_DEFAULT_FIELDS.keys())
    params: Dict[str, str] = {
        "get": ",".join(fields),
        "for": geography,
        "in": region,
        "key": api_key,
    }

    url = f"{CENSUS_BASE_URL}/{dataset}"
    query = urlencode(params)
    request = Request(url=f"{url}?{query}")
    with urlopen(request, timeout=10) as response:
        if response.status != 200:
            body = response.read().decode("utf-8", "ignore")
            raise CensusApiError(
                f"Census API request failed with status {response.status}: {body}"
            )
        payload = json.loads(response.read().decode("utf-8"))
    headers = payload[0]
    rows = payload[1:]

    features: List[CensusFeature] = []
    for row in rows:
        row_dict = dict(zip(headers, row))
        attributes: Dict[str, Optional[float]] = {}
        for field_name, alias in CENSUS_DEFAULT_FIELDS.items():
            if field_name not in row_dict:
                continue
            value = row_dict[field_name]
            if not value:
                attributes[alias] = None
                continue
            if alias in {"latitude", "longitude"}:
                try:
                    attributes[alias] = float(value)
                except ValueError:
                    attributes[alias] = None
                continue
            try:
                attributes[alias] = float(value)
            except ValueError:
                attributes[alias] = None
        geoid_parts = [row_dict[k] for k in headers if k.startswith("state") or k.startswith("county") or k.startswith("tract")]
        geoid = "".join(geoid_parts)
        centroid = None
        if attributes.get("latitude") is not None and attributes.get("longitude") is not None:
            centroid = Coordinate(latitude=attributes["latitude"], longitude=attributes["longitude"])
        features.append(
            CensusFeature(
                geoid=geoid,
                name=row_dict.get("NAME", ""),
                total_population=int(attributes.get("total_population") or 0),
                population_density=attributes.get("population_density"),
                median_income=attributes.get("median_income"),
                centroid=centroid,
                raw=row_dict,
            )
        )
    return features
