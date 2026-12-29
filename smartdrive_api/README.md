# SmartDrive API (local reproducible reference)

This is a read-only FastAPI service for the published historical evaluation snapshot and any provenance-verified replay rows supplied with the portfolio. It does **not** serve a trained XGBoost model, access live TLC trip records, imply real-time alerts, or claim production deployment.

## Run

With Python 3.11+ and the project checkout:

```shell
cd smartdrive_api
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest -v
python -m uvicorn smartdrive_api:app --host 127.0.0.1 --port 8000
```

Open [the API's local interactive Swagger documentation](http://127.0.0.1:8000/docs). The service defaults to the repo's `docs/smartdrive/data/` folder; set `SMARTDRIVE_DATA_DIR` to an alternate directory containing `metrics.json` and `replay.json` if needed.

| Endpoint | Purpose |
|---|---|
| GET /health | Service liveness and explicit no-live-feed status. |
| GET /metrics | Original reported **December 2025 holdout** metrics and provenance. |
| GET /replay | Historical sample rows, optionally filtered by `zone_id`, inclusive `start`/`end` source-local hour strings or offset-aware hours, `limit` (1–500), and `offset`. |
| GET /monitoring | Historical data completeness and sample MAE/RMSE, calculated separately from actual/predicted pairs. No drift/safety/SLA claim. |
| POST /baseline/forecast | Demonstrates the previous-hour naive baseline from the supplied nonnegative integer observed count; no trained-model inference. |

The equivalent `/v1/...` routes are available. For example:

```shell
curl -X POST 'http://127.0.0.1:8000/baseline/forecast' \
  -H 'Content-Type: application/json' \
  -d '{"previous_observed_count":23}'
```

Returns prediction 23 and explicit `previous_hour_naive` scope, not XGBoost. Replay returns 503 if no valid verified historical rows are published and returns an empty successful result if valid rows exist but none match filters. Monitoring reports unavailable values when no matching paired sample exists.

## Input contract

- `metrics.json`: `{"evaluation":{"period": "...", "observations": 194928, "zones": 262, "hours": 744, "models":[{"name":"...","mae":3.5497,"rmse":10.4778}], "top10_overlap_pct":82.90,"top10_excluding_airports_pct":83.88,"rmse_reduction_pct":36.27},"provenance":{"source":"...","description":"..."}}`
- `replay.json`: `{"schema_version":1,"provenance":{"source":"...","description":"..."},"rows":[]}`. Each row admits timestamp (exact source-local `YYYY-MM-DDTHH:00:00` with optional `±HH:MM` offset), integer `zone_id`, `zone_name`, nonnegative integer `actual`, nullable nonnegative `xgboost`/`baseline`, and optional `borough`, `lat`, and `lon` fields. Unknown historical predictions must remain null. Duplicate zone-hour keys and mixed offset-aware/naive source times are invalid. Naive filter bounds compare source-local wall-clock labels; bounds with offsets compare absolute times. Both coordinates must be present or both null.
- Provenance is descriptive metadata; the service validates data structure and logical bounds, not model authenticity. Only publish rows reconciled against an authorized source with independently checked provenance. Test fixtures are synthetic and never intended for public demonstration as model results.

## Deployment boundary

The public GitHub Pages frontend is static. This API remains local/reproducible unless explicitly hosted on a supported backend. Do not expose the development server to the public Internet or treat it as production-hardened; production operation needs authentication/authorization as appropriate, deployment controls, request budgets, observability, and verified fresh model artifacts/data.
