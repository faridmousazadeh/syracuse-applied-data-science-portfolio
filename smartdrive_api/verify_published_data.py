"""Validate published dataset schemas and API through the actual repository data."""
from fastapi.testclient import TestClient
from smartdrive_api import app, default_data_dir, ReplayData

with TestClient(app) as client:
    health = client.get("/health")
    assert health.status_code == 200 and health.json()["live_feed"] is False
    metrics = client.get("/metrics")
    assert metrics.status_code == 200, metrics.text
    models = metrics.json()["evaluation"]["models"]
    assert models, "Need a published reported historical model comparison."
    data_path = default_data_dir() / "replay.json"
    published = ReplayData.model_validate_json(data_path.read_bytes())
    replay = client.get("/replay", params={"limit": 5})
    if published.rows:
        assert replay.status_code == 200, replay.text
        assert replay.json()["total"] == len(published.rows)
        assert replay.json()["rows"][0]["timestamp"]
    else:
        assert replay.status_code == 503
    monitor = client.get("/monitoring")
    assert monitor.status_code == 200, monitor.text
    result = monitor.json()
    assert result["sample_observations"] == len(published.rows)
    assert result["drift_status"] == "not_assessed"
    assert result["live_feed"] is False
    for field in ("xgboost", "baseline"):
        expected = sum(getattr(row, field) is not None for row in published.rows)
        assert result["models"][field]["paired_observations"] == expected
    baseline = client.post("/baseline/forecast", json={"previous_observed_count": 17})
    assert baseline.status_code == 200 and baseline.json()["prediction"] == 17
    print(f"Published data/API checks passed: {len(published.rows)} historical sample rows; {len(models)} historical reported model entries.")
