# FleetSense Phase 2 – Technical Design

## 1. Targets

- Forecast hourly trip demand per zone.
- Forecast horizon: next seven days.
- Prediction target: number of trips per zone per hour.
- Client-specific outputs:
  - Clinic hours: 06:00–22:00
  - Overnight: 22:00–06:00
- Daily totals will be calculated from hourly forecasts.

## 2. Feature List

Proposed features:

- Lag features: 1 hour, 24 hours and 168 hours.
- Rolling demand averages: 24 hours and 7 days.
- Calendar features: hour, day of week, month and weekend.
- Public-holiday indicator.

All features must use information available at the forecast time. Rolling features must exclude the current target and future observations.

## 3. Time-Based Split Plan

- Train using earlier historical observations.
- Validate using later observations.
- Test using the most recent unseen period.
- Use rolling-origin backtesting with at least three folds.
- Never randomly shuffle time-series observations.

Exact date boundaries will be finalized after inspecting the available dataset.

## 4. Seasonal-Naive Baseline

Use the same hour from the previous week as the forecast.

Formula:

Forecast(t) = Actual(t - 168 hours)

Evaluate the baseline using Mean Absolute Error (MAE) and compare every candidate model against it.

## 5. API Contract

Proposed endpoint:

GET /forecast/{zone_id}

Expected response:

- zone_id
- forecast_start
- forecast_end
- hourly_forecasts
- daily_clinic_hours_totals
- daily_overnight_totals
- model_version

Additional endpoint:

GET /version

The API will validate inputs and provide OpenAPI documentation.

## 6. Pending Mentor Decisions

- Confirm dataset and zone mapping for Harbourline's Newark business question.
- Confirm timezone and daylight-saving-time handling.
- Confirm target definition and evaluation metrics.
- Approve the time-based split and API contract.

**Status:** Draft – Pending mentor approval.
