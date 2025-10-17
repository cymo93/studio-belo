from studio_belo.analytics import compute_business_distance_matrix, summarize_reviews
from studio_belo.models import Business, Coordinate, Review


def test_compute_business_distance_matrix():
    businesses = [
        Business(place_id="1", name="A", coordinate=Coordinate(0.0, 0.0)),
        Business(place_id="2", name="B", coordinate=Coordinate(0.0, 1.0)),
        Business(place_id="3", name="C", coordinate=Coordinate(1.0, 0.0)),
    ]
    matrix = compute_business_distance_matrix(businesses)
    rows = matrix.as_rows()
    assert len(rows) == 3
    # Distances should be symmetric pair counts
    place_ids = {row["origin_place_id"] for row in rows} | {row["destination_place_id"] for row in rows}
    assert place_ids == {"1", "2", "3"}


def test_summarize_reviews():
    businesses = [
        Business(
            place_id="1",
            name="A",
            coordinate=Coordinate(0.0, 0.0),
            reviews=[Review(author_name="Alice", rating=5, text="Great service")],
        ),
        Business(
            place_id="2",
            name="B",
            coordinate=Coordinate(0.0, 0.0),
            reviews=[Review(author_name="Bob", rating=3, text="Okay cut")],
        ),
    ]
    summary = summarize_reviews(businesses)
    assert summary["review_count"] == 2
    assert summary["average_rating"] == 4
    assert "great" in summary["common_words"]
