"""Command line interface for Studio Belo."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict

from .models import Coordinate
from .pipeline import PipelineConfig, build_barbershop_dataset


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Studio Belo intelligence toolkit")
    parser.add_argument("latitude", type=float, help="Latitude of the search center")
    parser.add_argument("longitude", type=float, help="Longitude of the search center")
    parser.add_argument(
        "--radius",
        type=int,
        default=2500,
        help="Search radius in meters for Google Places",
    )
    parser.add_argument(
        "--keyword",
        default="barbershop",
        help="Keyword to pass to Google Places",
    )
    parser.add_argument(
        "--place-type",
        default="hair_care",
        help="Place type for Google Places",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("studio_belo_output.json"),
        help="Where to write the resulting dataset",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    config = PipelineConfig(
        center=Coordinate(latitude=args.latitude, longitude=args.longitude),
        search_radius_meters=args.radius,
        keyword=args.keyword,
        place_type=args.place_type,
    )

    result = build_barbershop_dataset(config)

    payload: Dict[str, Any] = {
        "business_count": len(result.businesses),
        "census_feature_count": len(result.census_features),
        "distance_matrix": result.distance_matrix.as_rows() if result.distance_matrix else [],
        "review_summary": result.review_summary,
        "businesses": [business.raw for business in result.businesses],
        "census_features": [feature.raw for feature in result.census_features],
        "population_proximities": [
            {
                "business_place_id": proximity.business.place_id,
                "census_geoid": proximity.census_feature.geoid if proximity.census_feature else None,
                "distance_meters": proximity.distance_meters,
                "summary": proximity.summary,
            }
            for proximity in result.population_proximities
        ],
    }

    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True))
    print(f"Wrote dataset to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
