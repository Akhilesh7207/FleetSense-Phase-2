
import holidays
import pandas as pd


def add_lag_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add previous 1-hour, 24-hour, and 168-hour demand."""
    result = df.sort_values(["zone_id", "pickup_hour"]).copy()

    for lag in (1, 24, 168):
        result[f"lag_{lag}h"] = (
            result.groupby("zone_id")["trip_count"].shift(lag)
        )

    return result


def add_rolling_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add past 24-hour and 168-hour average demand."""
    result = df.sort_values(["zone_id", "pickup_hour"]).copy()

    for window in (24, 168):
        result[f"rolling_mean_{window}h"] = (
            result.groupby("zone_id")["trip_count"]
            .transform(
                lambda values: values.shift(1).rolling(
                    window=window,
                    min_periods=window,
                ).mean()
            )
        )

    return result


def add_calendar_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add hour, weekday, month, and weekend features."""
    result = df.copy()
    timestamps = pd.to_datetime(result["pickup_hour"])

    result["hour"] = timestamps.dt.hour
    result["day_of_week"] = timestamps.dt.day_of_week
    result["month"] = timestamps.dt.month
    result["is_weekend"] = (
        timestamps.dt.day_of_week >= 5
    ).astype(int)

    return result


def add_public_holiday_features(
    df: pd.DataFrame,
    subdivision: str = "NJ",
) -> pd.DataFrame:
    """Add a US public-holiday indicator."""
    result = df.copy()
    timestamps = pd.to_datetime(result["pickup_hour"])

    years = timestamps.dt.year.unique().tolist()

    us_holidays = holidays.country_holidays(
        "US",
        subdiv=subdivision,
        years=years,
    )

    result["is_public_holiday"] = (
        timestamps.dt.date.isin(us_holidays)
    ).astype(int)

    return result
