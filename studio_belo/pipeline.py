"""High-level orchestration for building business intelligence datasets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional

from .census import fetch_demographics
from .google_places import nearby_search, place_details
from .models import Business, CensusFeature, Coordinate
from .analytics import (
    BusinessDistanceMatrix,
    PopulationProximity,
    compute_business_distance_matrix,
    find_population_proximity,
    summarize_reviews,
)


@dataclass
class PipelineConfig:
    """Configuration for building a business intelligence dataset."""

    center: Coordinate
    search_radius_meters: int = 2_500
    keyword: str = "barbershop"
    place_type: Optional[str] = "hair_care"
    include_reviews: bool = True
    census_geography: str = "tract:*"
    census_region: str = "state:06"  # Default to California
    max_population_distance_meters: float = 10_000


@dataclass
class PipelineResult:
    businesses: List[Business]
    census_features: List[CensusFeature]
    distance_matrix: Optional[BusinessDistanceMatrix]
    review_summary: dict
    population_proximities: List[PopulationProximity]


def enrich_businesses_with_details(businesses: Iterable[Business]) -> List[Business]:
    """Fetch detailed business attributes for the provided businesses."""

    detailed: List[Business] = []
    for business in businesses:
        fields = [
            "place_id",
            "name",
            "formatted_address",
            "formatted_phone_number",
            "website",
            "rating",
            "user_ratings_total",
            "review",
        ]
        try:
            detailed_business = place_details(business.place_id, fields=fields)
            detailed.append(detailed_business)
        except Exception:  # pragma: no cover - network errors
            detailed.append(business)
    return detailed


def build_barbershop_dataset(config: PipelineConfig) -> PipelineResult:
    """Run the end-to-end pipeline for discovering barbershops and demographics."""

    businesses = list(
        nearby_search(
            location=config.center,
            radius=config.search_radius_meters,
            keyword=config.keyword,
            type_=config.place_type,
        )
    )
    if config.include_reviews:
        businesses = enrich_businesses_with_details(businesses)

    census_features = fetch_demographics(
        geography=config.census_geography,
        region=config.census_region,
    )
    distance_matrix = compute_business_distance_matrix(businesses)
    review_summary = summarize_reviews(businesses)
    population_proximities = find_population_proximity(
        businesses=businesses,
        census_features=census_features,
        max_distance_meters=config.max_population_distance_meters,
    )

    return PipelineResult(
        businesses=businesses,
        census_features=census_features,
        distance_matrix=distance_matrix,
        review_summary=review_summary,
        population_proximities=population_proximities,
    )


__all__ = ["PipelineConfig", "PipelineResult", "build_barbershop_dataset"]
