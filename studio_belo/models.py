"""Data models used across the Studio Belo toolkit."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Iterable, List, Optional, Sequence


@dataclass
class Coordinate:
    """Simple latitude/longitude coordinate."""

    latitude: float
    longitude: float

    def as_tuple(self) -> tuple[float, float]:
        return (self.latitude, self.longitude)


@dataclass
class Review:
    """Represents a review snippet for a business."""

    author_name: Optional[str]
    rating: Optional[float]
    text: Optional[str]
    relative_time_description: Optional[str] = None
    time: Optional[datetime] = None


@dataclass
class Business:
    """Normalized business record returned by Google Places."""

    place_id: str
    name: str
    coordinate: Coordinate
    formatted_address: Optional[str] = None
    rating: Optional[float] = None
    user_ratings_total: Optional[int] = None
    types: Sequence[str] = field(default_factory=list)
    phone_number: Optional[str] = None
    website: Optional[str] = None
    reviews: Sequence[Review] = field(default_factory=list)
    raw: Dict = field(default_factory=dict)


@dataclass
class CensusFeature:
    """Represents a demographic observation for a geographic feature."""

    geoid: str
    name: str
    total_population: Optional[int]
    population_density: Optional[float]
    median_income: Optional[float]
    centroid: Optional[Coordinate] = None
    geometry: Optional[Dict] = None
    raw: Dict = field(default_factory=dict)


@dataclass
class PopulationProximity:
    """Links a business with the surrounding demographic data."""

    business: Business
    census_feature: Optional[CensusFeature]
    distance_meters: Optional[float]
    summary: Dict[str, Optional[float]] = field(default_factory=dict)


@dataclass
class DistanceObservation:
    """Pairwise distance between two businesses."""

    origin: Business
    destination: Business
    distance_meters: float


@dataclass
class BusinessDistanceMatrix:
    """Container for pairwise distance calculations."""

    observations: Iterable[DistanceObservation]

    def as_rows(self) -> List[Dict[str, object]]:
        return [
            {
                "origin_place_id": obs.origin.place_id,
                "destination_place_id": obs.destination.place_id,
                "distance_meters": obs.distance_meters,
            }
            for obs in self.observations
        ]
