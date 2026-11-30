import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def sample_df():
    rng = np.random.default_rng(0)
    n = 200
    return pd.DataFrame({
        "age": rng.integers(18, 80, n),
        "income": rng.normal(50000, 15000, n),
        "group": rng.choice(["A", "B"], n),
        "city": rng.choice(["X", "Y", "Z"], n),
        "date": pd.date_range("2022-01-01", periods=n, freq="D"),
        "score": rng.normal(50, 10, n),
    })


@pytest.fixture
def messy_df():
    return pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "Name": [" alice", "BOB", "Bob ", "carol", " Carol"],
        "val": [1.0, np.nan, 3.0, 100.0, 5.0],
        "const": [7, 7, 7, 7, 7],
    })