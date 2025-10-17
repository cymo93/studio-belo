"""Utilities for interacting with the Google Places API."""

from __future__ import annotations

import json
import os
from urllib.parse import urlencode
from urllib.request import urlopen, Request
from typing import Dict, Iterable, Iterator, List, Optional

from .models import Business, Coordinate, Review

GOOGLE_PLACES_BASE_URL = "https://maps.googleapis.com/maps/api/place"


class GooglePlacesError(RuntimeError):
    """Raised when Google Places returns an error response."""


def _require_api_key(api_key: Optional[str]) -> str:
    if not api_key:
        raise GooglePlacesError(
            "A Google Maps API key is required. Provide it via the ``GOOGLE_MAPS_API_KEY`` "
            "environment variable or pass it explicitly."
        )
    return api_key


def _parse_reviews(payload: Dict) -> List[Review]:
    reviews: List[Review] = []
    for review in payload.get("reviews", []) or []:
        reviews.append(
            Review(
                author_name=review.get("author_name"),
                rating=review.get("rating"),
                text=review.get("text"),
                relative_time_description=review.get("relative_time_description"),
            )
        )
    return reviews


def _parse_business(result: Dict) -> Business:
    geometry = result.get("geometry", {})
    location = geometry.get("location", {})
    coordinate = Coordinate(
        latitude=location.get("lat", 0.0),
        longitude=location.get("lng", 0.0),
    )
    return Business(
        place_id=result["place_id"],
        name=result.get("name", ""),
        coordinate=coordinate,
        formatted_address=result.get("formatted_address"),
        rating=result.get("rating"),
        user_ratings_total=result.get("user_ratings_total"),
        types=result.get("types", []),
        raw=result,
    )


def nearby_search(
    *,
    location: Coordinate,
    radius: int,
    keyword: Optional[str] = None,
    type_: Optional[str] = None,
    api_key: Optional[str] = None,
) -> Iterator[Business]:
    """Yield businesses returned by the Places Nearby Search API."""

    api_key = _require_api_key(api_key or os.getenv("GOOGLE_MAPS_API_KEY"))
    params: Dict[str, object] = {
        "location": f"{location.latitude},{location.longitude}",
        "radius": radius,
        "key": api_key,
    }
    if keyword:
        params["keyword"] = keyword
    if type_:
        params["type"] = type_

    next_page_token: Optional[str] = None
    while True:
        if next_page_token:
            params["pagetoken"] = next_page_token
        query = urlencode(params)
        request = Request(
            url=f"{GOOGLE_PLACES_BASE_URL}/nearbysearch/json?{query}",
            headers={"User-Agent": "studio-belo/1.0"},
        )
        with urlopen(request, timeout=10) as response:
            if response.status != 200:
                body = response.read().decode("utf-8", "ignore")
                raise GooglePlacesError(
                    f"Google Places request failed with status {response.status}: {body}"
                )
            payload = json.loads(response.read().decode("utf-8"))
        status = payload.get("status")
        if status not in {"OK", "ZERO_RESULTS"}:
            raise GooglePlacesError(f"Google Places returned error status: {status}")
        for result in payload.get("results", []) or []:
            yield _parse_business(result)
        next_page_token = payload.get("next_page_token")
        if not next_page_token:
            break


def place_details(
    place_id: str,
    *,
    fields: Optional[Iterable[str]] = None,
    api_key: Optional[str] = None,
) -> Business:
    """Retrieve detailed information for a single business."""

    api_key = _require_api_key(api_key or os.getenv("GOOGLE_MAPS_API_KEY"))
    params: Dict[str, object] = {"place_id": place_id, "key": api_key}
    if fields:
        params["fields"] = ",".join(fields)

    query = urlencode(params)
    request = Request(
        url=f"{GOOGLE_PLACES_BASE_URL}/details/json?{query}",
        headers={"User-Agent": "studio-belo/1.0"},
    )
    with urlopen(request, timeout=10) as response:
        if response.status != 200:
            body = response.read().decode("utf-8", "ignore")
            raise GooglePlacesError(
                f"Google Place Details request failed with status {response.status}: {body}"
            )
        payload = json.loads(response.read().decode("utf-8"))
    status = payload.get("status")
    if status not in {"OK", "ZERO_RESULTS"}:
        raise GooglePlacesError(f"Google Place Details returned error status: {status}")
    result = payload.get("result", {})
    business = _parse_business(result)
    business.phone_number = result.get("formatted_phone_number")
    business.website = result.get("website")
    business.reviews = _parse_reviews(result)
    return business
