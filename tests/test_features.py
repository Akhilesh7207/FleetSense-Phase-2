
import pandas as pd
import pytest

from fleetsense.features import (
    add_calendar_features,
    add_lag_features,
    add_public_holiday_features,
    add_rolling_features,
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "zone_id": [1] * 200,
        "pickup_hour": pd.date_range(
            "2025-10-01",
            periods=200,
            freq="h",
        ),
        "trip_count": list(range(1, 201)),
    })


def test_lag_features(sample_data):
    result = add_lag_features(sample_data)

    assert pd.isna(result.loc[0, "lag_1h"])
    assert result.loc[1, "lag_1h"] == 1
    assert result.loc[24, "lag_24h"] == 1
    assert result.loc[168, "lag_168h"] == 1


def test_rolling_features(sample_data):
    result = add_rolling_features(sample_data)

    assert pd.isna(result.loc[22, "rolling_mean_24h"])
    assert result.loc[24, "rolling_mean_24h"] == pytest.approx(12.5)
    assert pd.isna(result.loc[166, "rolling_mean_168h"])
    assert result.loc[168, "rolling_mean_168h"] == pytest.approx(84.5)


def test_calendar_features(sample_data):
    result = add_calendar_features(sample_data)

    assert result.loc[0, "hour"] == 0
    assert result.loc[0, "day_of_week"] == 2
    assert result.loc[0, "month"] == 10
    assert result.loc[0, "is_weekend"] == 0


def test_public_holiday_features():
    sample = pd.DataFrame({
        "zone_id": [1, 1],
        "pickup_hour": pd.to_datetime([
            "2025-07-04 10:00:00",
            "2025-07-05 10:00:00",
        ]),
        "trip_count": [10, 20],
    })

    result = add_public_holiday_features(sample)

    assert result.loc[0, "is_public_holiday"] == 1
    assert result.loc[1, "is_public_holiday"] == 0

def test_lag_features_do_not_use_future_values():
    sample = pd.DataFrame({
        "zone_id": [1, 1, 1],
        "pickup_hour": pd.date_range(
            "2025-10-01 09:00:00",
            periods=3,
            freq="h",
        ),
        "trip_count": [10, 20, 30],
    })

    result = add_lag_features(sample)

    # At 11:00, lag_1h must use the 10:00 demand.
    assert result.loc[2, "lag_1h"] == 20

def test_rolling_features_do_not_use_future_values():
    sample = pd.DataFrame({
        "zone_id": [1] * 26,
        "pickup_hour": pd.date_range(
            "2025-10-01",
            periods=26,
            freq="h",
        ),
        "trip_count": list(range(1, 27)),
    })

    original_result = add_rolling_features(sample)

    # Change the demand one hour after the forecast time.
    modified_sample = sample.copy()
    modified_sample.loc[25, "trip_count"] = 9999

    modified_result = add_rolling_features(modified_sample)

    # The feature at hour 24 must remain unchanged.
    assert (
        original_result.loc[24, "rolling_mean_24h"]
        == modified_result.loc[24, "rolling_mean_24h"]
    )

    # It must use only the previous 24 hours.
    assert original_result.loc[24, "rolling_mean_24h"] == pytest.approx(12.5)
