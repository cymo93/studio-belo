# Studio Belo

Studio Belo is a lightweight toolkit for building geographic intelligence datasets. The
project demonstrates how to combine the Google Places and US Census APIs to discover
business locations (barbershops by default), collect review snippets, and overlay public
demographic data.

## Features

- Discover businesses around a coordinate with Google Places Nearby Search.
- Enrich businesses with Place Details including ratings and review snippets.
- Fetch demographic indicators from the US Census Bureau.
- Compute pairwise distance matrices and review sentiment summaries.
- Export consolidated datasets for downstream analysis.

## Requirements

- Python 3.11+
- Google Maps Platform API key with Places enabled (`GOOGLE_MAPS_API_KEY`).
- US Census API key (`CENSUS_API_KEY`).

Optional development dependencies (for running the unit tests) are listed in
`requirements.txt`. Install them with `pip install -r requirements.txt`.

## Usage

Run the CLI to build a dataset centered around a latitude/longitude pair. For example,
to search a 2.5km radius around downtown Los Angeles:

```bash
export GOOGLE_MAPS_API_KEY=your_key
export CENSUS_API_KEY=your_key
python -m studio_belo.cli 34.0522 -118.2437 --radius 3000
```

The command writes a JSON document (`studio_belo_output.json` by default) containing the
raw Google Places responses, Census features, a distance matrix, and a review summary.

## Extending

- Modify `PipelineConfig` to adjust keywords, place types, or demographic regions.
- Use `analytics.compute_business_distance_matrix` for custom clustering or
  visualization pipelines.
- Integrate with tools like PostGIS, Kepler.gl, or Superset for rich mapping and
  dashboard experiences.
