import pandas as pd
import pytest

from app.data import name_comparisons, top_names


@pytest.fixture
def counts():
    return pd.DataFrame(
        [
            dict(
                zipcode="10001",
                dog_name="LUNA",
                local_count=1,
                zip_total=2,
                city_share=0.2,
                city_count=1,
            ),
            dict(
                zipcode="10001",
                dog_name="MILO",
                local_count=1,
                zip_total=2,
                city_share=0.8,
                city_count=4,
            ),
            dict(
                zipcode="10002",
                dog_name="MILO",
                local_count=3,
                zip_total=3,
                city_share=0.8,
                city_count=4,
            ),
        ]
    )


def test_absent_name_in_a_zip_is_zero_not_missing(counts):
    result = name_comparisons(counts, "LUNA").set_index("zipcode")
    assert len(result) == 2
    assert result.loc["10002", "local_count"] == 0
    assert result.loc["10002", "difference_pp"] == pytest.approx(-20)
    assert result.loc["10001", "difference_pp"] == pytest.approx(30)


def test_display_filter_does_not_recompute_city_benchmark(counts):
    result = name_comparisons(counts, "LUNA")
    filtered = result[result.zip_total >= 3]
    assert filtered.city_share.tolist() == [0.2]
    assert filtered.city_count.tolist() == [1]


def test_top_names_use_count_then_alphabetical_tie_break(counts):
    assert top_names(counts, "10001").dog_name.tolist() == ["LUNA", "MILO"]
    assert top_names(counts, "10002").dog_name.tolist() == ["MILO"]


def test_unknown_name_does_not_fabricate_a_benchmark(counts):
    assert name_comparisons(counts, "NOT PRESENT").empty
