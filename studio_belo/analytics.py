"""Analytical utilities for Studio Belo."""

from __future__ import annotations

import math
from collections import Counter
from statistics import mean
from typing import Iterable, List, Optional, Sequence

from .models import (
    Business,
    BusinessDistanceMatrix,
    CensusFeature,
    Coordinate,
    DistanceObservation,
    PopulationProximity,
)

EARTH_RADIUS_METERS = 6_371_000


def _haversine_distance(origin: Coordinate, destination: Coordinate) -> float:
    """Compute the great-circle distance in meters between two coordinates."""

    lat1, lon1 = math.radians(origin.latitude), math.radians(origin.longitude)
    lat2, lon2 = math.radians(destination.latitude), math.radians(destination.longitude)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_METERS * c


def compute_business_distance_matrix(businesses: Sequence[Business]) -> BusinessDistanceMatrix:
    """Return the pairwise distance matrix for a set of businesses."""

    observations: List[DistanceObservation] = []
    for i, origin in enumerate(businesses):
        for destination in businesses[i + 1 :]:
            distance = _haversine_distance(origin.coordinate, destination.coordinate)
            observations.append(
                DistanceObservation(origin=origin, destination=destination, distance_meters=distance)
            )
    return BusinessDistanceMatrix(observations=observations)


def find_population_proximity(
    *,
    businesses: Sequence[Business],
    census_features: Sequence[CensusFeature],
    max_distance_meters: float,
) -> List[PopulationProximity]:
    """Link businesses to the nearest demographic observation within a threshold."""

    proximities: List[PopulationProximity] = []
    for business in businesses:
        closest_feature: Optional[PopulationProximity] = None
        for feature in census_features:
            if not feature.centroid:
                continue
            distance = _haversine_distance(business.coordinate, feature.centroid)
            if distance > max_distance_meters:
                continue
            summary = {
                "distance_meters": distance,
                "total_population": feature.total_population,
                "population_density": feature.population_density,
                "median_income": feature.median_income,
            }
            candidate = PopulationProximity(
                business=business,
                census_feature=feature,
                distance_meters=distance,
                summary=summary,
            )
            proximities.append(candidate)
            if not closest_feature or distance < (closest_feature.distance_meters or float("inf")):
                closest_feature = candidate
        if not closest_feature:
            proximities.append(
                PopulationProximity(
                    business=business,
                    census_feature=None,
                    distance_meters=None,
                    summary={},
                )
            )
    return proximities


def summarize_reviews(businesses: Iterable[Business]) -> dict:
    """Generate summary statistics about customer sentiment."""

    ratings = [review.rating for business in businesses for review in business.reviews if review.rating]
    words = [word.lower() for business in businesses for review in business.reviews if review.text for word in review.text.split()]
    summary = {
        "review_count": len(ratings),
        "average_rating": mean(ratings) if ratings else None,
        "common_words": [word for word, _ in Counter(words).most_common(10)],
    }
    return summary
