"""
Tests for Inflation & Price Tracker.
"""

import pytest
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data.generate_prices import generate_price_series, compute_cpi, detect_anomalies, save_to_sqlite
from src.tracker import PriceTracker


@pytest.fixture
def sample_db(tmp_path):
    db = str(tmp_path / "test_prices.db")
    df = generate_price_series(months=24, seed=7)
    save_to_sqlite(df, db)
    return db


def test_generate_series():
    df = generate_price_series(months=12, seed=1)
    assert len(df) == 12 * 10  # 10 categories
    assert "price_index" in df.columns
    assert df["category"].nunique() == 10


def test_compute_cpi():
    df = generate_price_series(months=18, seed=2)
    cpi = compute_cpi(df)
    assert len(cpi) == 18
    assert "cpi" in cpi.columns
    assert "mom_pct" in cpi.columns


def test_detect_anomalies():
    df = generate_price_series(months=36, seed=3)
    anom = detect_anomalies(df, z_thresh=2.0)
    assert isinstance(anom, type(df))
    if not anom.empty:
        assert "z_score" in anom.columns
        assert "direction" in anom.columns


def test_tracker_load(sample_db):
    t = PriceTracker(sample_db)
    prices = t.get_prices()
    assert not prices.empty
    cpi = t.get_cpi()
    assert not cpi.empty
    summary = t.category_summary()
    assert len(summary) == 10
    snap = t.latest_snapshot()
    assert "latest_cpi" in snap
    assert snap["n_categories"] == 10


def test_tracker_category_filter(sample_db):
    t = PriceTracker(sample_db)
    food = t.get_prices(category="Food & Beverages")
    assert not food.empty
    assert food["category"].nunique() == 1
