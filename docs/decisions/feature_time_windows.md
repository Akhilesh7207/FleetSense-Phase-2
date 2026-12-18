# Decision Log: Forecasting Feature Time Windows

**Project:** FleetSense Phase 2  
**Date:** 18 December 2026  
**Status:** Implemented and unit-tested

## 1. Objective

Define the time windows and availability rules for forecasting features to prevent data leakage.

Every feature used to predict demand at forecast time `t` must use only information available at or before that forecast is issued. Historical demand features must not use observations from time `t` or later.

## 2. Feature definitions

| Feature | Time window / definition | Leakage prevention |
|---|---|---|
| `lag_1h` | Demand at `t - 1 hour` | Uses previous hour only |
| `lag_24h` | Demand at `t - 24 hours` | Uses previous day's same hour |
| `lag_168h` | Demand at `t - 168 hours` | Uses previous week's same hour |
| `rolling_mean_24h` | Mean demand from `t - 24h` through `t - 1h` | Current and future hours excluded |
| `rolling_mean_168h` | Mean demand from `t - 168h` through `t - 1h` | Current and future hours excluded |
| `hour` | Hour component of forecast timestamp `t` | Known from calendar |
| `day_of_week` | Weekday of forecast timestamp `t` | Known from calendar |
| `month` | Month of forecast timestamp `t` | Known from calendar |
| `is_weekend` | 1 if forecast date is Saturday or Sunday; otherwise 0 | Known from calendar |
| `is_public_holiday` | 1 if forecast date is a US/NJ public holiday; otherwise 0 | Calendar-derived; NJ is the current implementation assumption pending confirmation |

## 3. Implementation decisions

1. Lag features use grouped `shift()` operations by zone.
2. Rolling features use `shift(1)` before calculating rolling averages.
3. Rolling windows require the full 24 or 168 previous observations.
4. Missing historical values during the initial warm-up period remain null; they are not replaced with zero.
5. Calendar and holiday features use the forecast timestamp and do not depend on future demand observations.
6. Time-series rows are sorted by zone and timestamp before historical features are calculated.

## 4. Leakage testing

The following automated tests verify historical feature behavior:

- `test_lag_features_do_not_use_future_values`
- `test_rolling_features_do_not_use_future_values`

The lag test checks that the third hour uses the second hour's demand.

The rolling test changes a future hour's demand and verifies that the earlier rolling feature remains unchanged.

## 5. Validation

- All feature-function unit tests pass.
- Both future-value leakage tests pass.
- Ruff code-quality checks pass.
- Full pytest suite is run using `make check`.

## 6. Important limitation

The current feature dataset contains October 2025 only. Therefore, the first 168 hours do not have sufficient historical observations for all lag and rolling features. These values remain null until sufficient history is available.

## 7. Pending clarification

The implementation currently uses the US New Jersey holiday calendar (`subdivision="NJ"`). This is an implementation assumption based on the Newark client context, not a confirmed mentor decision. The applicable holiday jurisdiction and timezone should be confirmed before production forecasting.