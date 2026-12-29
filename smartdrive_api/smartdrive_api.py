"""SmartDrive historical-replay API — no live ingestion or trained-model serving."""
from __future__ import annotations

import json
import math
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

MAX_DATA_BYTES = 25_000_000
HOUR_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:00:00(?:[+-]\d{2}:\d{2})?$")
Count = Annotated[int, Field(strict=True, ge=0, le=1_000_000)]
Nonnegative = Annotated[float, Field(strict=True, ge=0, allow_inf_nan=False)]
Percent = Annotated[float, Field(strict=True, ge=0, le=100, allow_inf_nan=False)]
ZoneID = Annotated[int, Field(strict=True, gt=0, le=100_000)]

def parse_hour(value: str) -> datetime:
    """Parse an hour label, preserving an explicit source UTC offset if present."""
    try:
        if not HOUR_PATTERN.fullmatch(value):
            raise ValueError
        return datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("Use YYYY-MM-DDTHH:00:00, optionally followed by ±HH:MM.") from exc


class Provenance(BaseModel):
    model_config = ConfigDict(extra="allow")
    source: str = Field(min_length=1)
    description: str = Field(min_length=1)


class ReplayRow(BaseModel):
    model_config = ConfigDict(extra="forbid")
    timestamp: str
    zone_id: ZoneID
    zone_name: str = Field(min_length=1)
    actual: Count
    xgboost: Nonnegative | None = None
    baseline: Nonnegative | None = None
    borough: str | None = None
    lat: Annotated[float, Field(strict=True, ge=-90, le=90, allow_inf_nan=False)] | None = None
    lon: Annotated[float, Field(strict=True, ge=-180, le=180, allow_inf_nan=False)] | None = None

    @model_validator(mode="after")
    def complete_coordinates(self) -> "ReplayRow":
        if (self.lat is None) != (self.lon is None):
            raise ValueError("Latitude and longitude must both be present or both null.")
        return self

    @field_validator("timestamp")
    @classmethod
    def valid_hour(cls, value: str) -> str:
        parse_hour(value)
        return value


class ReplayData(BaseModel):
    model_config = ConfigDict(extra="allow")
    schema_version: Literal[1]
    provenance: Provenance
    rows: list[ReplayRow]

    @model_validator(mode="after")
    def no_duplicate_observations(self) -> "ReplayData":
        timestamps = [parse_hour(row.timestamp) for row in self.rows]
        if len({t.tzinfo is not None for t in timestamps}) > 1:
            raise ValueError("Mixed offset-aware and offset-naive replay rows are not supported.")
        keys = {(time, row.zone_id) for row, time in zip(self.rows, timestamps)}
        if len(keys) != len(self.rows):
            raise ValueError("Duplicate zone-hour rows are not supported.")
        return self


class ModelMetrics(BaseModel):
    model_config = ConfigDict(extra="allow")
    name: str = Field(min_length=1)
    mae: Nonnegative
    rmse: Nonnegative

    @model_validator(mode="after")
    def consistent_errors(self) -> "ModelMetrics":
        if self.rmse < self.mae:
            raise ValueError("RMSE cannot be less than MAE.")
        return self


class Evaluation(BaseModel):
    model_config = ConfigDict(extra="allow")
    period: str = Field(min_length=1)
    observations: int = Field(gt=0)
    zones: int = Field(gt=0)
    hours: int = Field(gt=0)
    models: list[ModelMetrics] = Field(min_length=1)
    top10_overlap_pct: Percent
    top10_excluding_airports_pct: Percent
    rmse_reduction_pct: Percent

    @model_validator(mode="after")
    def consistent_observations(self) -> "Evaluation":
        if self.observations > self.zones * self.hours:
            raise ValueError("Observation count exceeds the zone-hour grid.")
        if len({m.name for m in self.models}) != len(self.models):
            raise ValueError("Duplicate model names.")
        return self


class MetricsData(BaseModel):
    model_config = ConfigDict(extra="allow")
    evaluation: Evaluation
    provenance: Provenance


class BaselineInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    previous_observed_count: Count


def default_data_dir() -> Path:
    configured = os.environ.get("SMARTDRIVE_DATA_DIR")
    if configured:
        return Path(configured)
    for path in Path(__file__).resolve().parents:
        candidate = path / "docs" / "smartdrive" / "data"
        if candidate.is_dir():
            return candidate
    return Path(__file__).resolve().parent / "data"


def read_validated(path: Path, cls):
    try:
        with path.open("rb") as handle:
            content = handle.read(MAX_DATA_BYTES + 1)
        if len(content) > MAX_DATA_BYTES:
            raise ValueError("Input exceeds local data limit.")
        return cls.model_validate_json(content)
    except (FileNotFoundError, OSError, ValueError, ValidationError):
        # Never reveal filesystem paths or data from malformed records.
        raise HTTPException(status_code=503, detail=f"{path.stem} data is unavailable or invalid.")


def filtered_rows(rows: list[ReplayRow], zone_id: int | None, start: str | None, end: str | None):
    try:
        lo = parse_hour(start) if start is not None else None
        hi = parse_hour(end) if end is not None else None
        if lo and hi:
            if (lo.tzinfo is None) != (hi.tzinfo is None):
                raise ValueError("Start and end must both use an offset, or both omit it.")
            if lo > hi:
                raise ValueError("Start must not be later than end.")
        def comparable(timestamp: datetime, bound: datetime) -> datetime:
            # Naive filters explicitly match the source-local wall-clock hour.
            if bound.tzinfo is None:
                return timestamp.replace(tzinfo=None)
            if timestamp.tzinfo is None:
                raise ValueError("Offset-aware filters require offset-aware source rows.")
            return timestamp

        result = []
        for row in rows:
            if zone_id is not None and row.zone_id != zone_id:
                continue
            t = parse_hour(row.timestamp)
            if lo and comparable(t, lo) < lo:
                continue
            if hi and comparable(t, hi) > hi:
                continue
            result.append((t, row))
        return [row for _, row in sorted(result, key=lambda pair: (pair[0], pair[1].zone_id))]
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

def model_error(rows: list[ReplayRow], model: str) -> dict:
    errors = [getattr(row, model) - row.actual for row in rows if getattr(row, model) is not None]
    n = len(errors)
    count = len(rows)
    return {
        "status": "available" if n else "unavailable",
        "paired_observations": n,
        "total_observations": count,
        "coverage_pct": round(100 * n / count, 4) if count else None,
        "mae": round(math.fsum(abs(e) for e in errors) / n, 4) if n else None,
        "rmse": round(math.sqrt(math.fsum(e * e for e in errors) / n), 4) if n else None,
    }


def create_app(data_dir: Path | None = None) -> FastAPI:
    data_dir = data_dir or default_data_dir()
    app = FastAPI(
        title="SmartDrive Historical Replay API",
        version="1.0.0",
        description=(
            "Historical, read-only NYC taxi pickup replay and reported model metrics. "
            "No live TLC feeds, stress-tested deployment, or XGBoost serving is claimed."
        ),
    )

    def replay_data() -> ReplayData:
        return read_validated(data_dir / "replay.json", ReplayData)

    @app.get("/health")
    @app.get("/v1/health", include_in_schema=False)
    def health():
        return {"status": "ok", "mode": "historical_replay", "live_feed": False, "trained_model_served": False}

    @app.get("/metrics")
    @app.get("/v1/metrics", include_in_schema=False)
    @app.get("/v1/models", include_in_schema=False)
    def metrics():
        data = read_validated(data_dir / "metrics.json", MetricsData)
        result = data.model_dump(mode="json")
        result.update({"scope": "reported_historical_holdout", "live_feed": False, "retrained_by_api": False})
        return result

    @app.get("/replay")
    @app.get("/v1/replay", include_in_schema=False)
    def replay(
        zone_id: Annotated[int | None, Query(gt=0, le=100_000)] = None,
        start: Annotated[str | None, Query(max_length=25)] = None,
        end: Annotated[str | None, Query(max_length=25)] = None,
        limit: Annotated[int, Query(ge=1, le=500)] = 100,
        offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
    ):
        data = replay_data()
        rows = filtered_rows(data.rows, zone_id, start, end)
        if not data.rows:
            raise HTTPException(status_code=503, detail="No verified historical replay rows have been published.")
        window = rows[offset:offset + limit]
        return {
            "schema_version": 1,
            "scope": "historical_sample_not_live",
            "provenance": data.provenance.model_dump(mode="json"),
            "total": len(rows),
            "limit": limit,
            "offset": offset,
            "rows": [row.model_dump(mode="json") for row in window],
        }

    @app.get("/monitoring")
    @app.get("/v1/monitoring", include_in_schema=False)
    def monitoring(
        zone_id: Annotated[int | None, Query(gt=0, le=100_000)] = None,
        start: Annotated[str | None, Query(max_length=25)] = None,
        end: Annotated[str | None, Query(max_length=25)] = None,
    ):
        try:
            data = replay_data()
        except HTTPException:
            # A missing or invalid dataset is shown as unavailable rather than
            # a healthy model. Keep historical reference claims on /metrics.
            data = None
        rows = filtered_rows(data.rows if data else [], zone_id, start, end)
        return {
            "scope": "historical_sample_only",
            "live_feed": False,
            "drift_status": "not_assessed",
            "sample_status": "available" if rows else "unavailable",
            "sample_observations": len(rows),
            "sample_start": rows[0].timestamp if rows else None,
            "sample_end": rows[-1].timestamp if rows else None,
            "provenance": data.provenance.model_dump(mode="json") if data else None,
            "models": {"xgboost": model_error(rows, "xgboost"), "baseline": model_error(rows, "baseline")},
            "note": "Errors are computed only on rows containing the actual and corresponding published prediction; they do not establish production drift or SLA performance.",
        }

    @app.post("/baseline/forecast")
    @app.post("/v1/baseline/forecast", include_in_schema=False)
    def baseline_forecast(payload: BaselineInput):
        return {
            "model": "previous_hour_naive",
            "previous_observed_count": payload.previous_observed_count,
            "prediction": payload.previous_observed_count,
            "scope": "demonstration",
            "live_feed": False,
            "note": "Naive previous-hour forecast: repeats the supplied observed count. This is not an XGBoost prediction.",
        }

    return app


app = create_app()
