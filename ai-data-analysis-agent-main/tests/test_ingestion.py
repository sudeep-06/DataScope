"""Ingestion tests."""

import pandas as pd

from datascope.ingestion import _normalise_columns


def test_normalise_columns_resolves_all_collisions():
    frame = pd.DataFrame(
        [[1, 2, 3, 4, 5]],
        columns=["a", "a", "a_2", "  ", " a "],
    )

    result = _normalise_columns(frame)

    assert list(result.columns) == [
        "a",
        "a_2",
        "a_2_2",
        "column_4",
        "a_3",
    ]
