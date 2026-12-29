"""API tests use explicitly synthetic fixtures, not purported SmartDrive outputs."""
import json
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from smartdrive_api import create_app

METRICS = {
    "evaluation": {
        "period": "December 2025 holdout", "observations": 194928, "zones": 262, "hours": 744,
        "models": [
            {"name": "Previous-hour baseline", "mae": 5.4343, "rmse": 16.4411},
            {"name": "Random Forest", "mae": 3.8293, "rmse": 11.5749},
            {"name": "Tuned XGBoost", "mae": 3.5497, "rmse": 10.4778},
        ],
        "top10_overlap_pct": 82.90, "top10_excluding_airports_pct": 83.88,
        "rmse_reduction_pct": 36.27,
    },
    "provenance": {"source": "Published SmartDrive README", "description": "Historical evaluation snapshot, not rerun in these tests."},
}
REPLAY = {
    "schema_version": 1,
    "provenance": {"source": "TEST FIXTURE ONLY", "description": "Synthetic values for exercising API calculations."},
    "rows": [
        {"timestamp": "2025-12-01T00:00:00", "zone_id": 1, "zone_name": "Test Zone One", "actual": 5, "xgboost": 4, "baseline": 8},
        {"timestamp": "2025-12-01T01:00:00", "zone_id": 1, "zone_name": "Test Zone One", "actual": 7, "xgboost": 9, "baseline": 5},
        {"timestamp": "2025-12-01T01:00:00", "zone_id": 2, "zone_name": "Test Zone Two", "actual": 0, "xgboost": None, "baseline": None},
    ],
}


class SmartDriveAPI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)
        self.write("metrics", METRICS)
        self.write("replay", REPLAY)
        self.client = TestClient(create_app(self.path))
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.temp.cleanup()

    def write(self, name, value):
        (self.path / f"{name}.json").write_text(json.dumps(value), encoding="utf-8")

    def test_health_and_metrics(self):
        self.assertFalse(self.client.get("/health").json()["live_feed"])
        result = self.client.get("/metrics")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["evaluation"]["models"][2]["rmse"], 10.4778)
        self.assertEqual(result.json()["scope"], "reported_historical_holdout")
        self.assertEqual(self.client.get("/v1/metrics").json(), result.json())

    def test_replay_filters_and_page(self):
        r = self.client.get("/replay", params={"zone_id": 1, "start": "2025-12-01T01:00:00", "limit": 1})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["total"], 1)
        self.assertEqual(r.json()["rows"][0]["actual"], 7)
        another = self.client.get("/replay", params={"offset": 1, "limit": 1}).json()
        self.assertEqual(another["total"], 3)
        self.assertEqual(another["rows"][0]["actual"], 7)
        self.assertEqual(self.client.get("/replay", params={"zone_id": 999}).json()["rows"], [])

    def test_offset_aware_replay(self):
        first = dict(REPLAY["rows"][0], timestamp="2025-12-15T18:00:00-05:00", borough="Queens", lat=40.6, lon=-73.8)
        self.write("replay", dict(REPLAY, rows=[first]))
        for start in ["2025-12-15T18:00:00", "2025-12-15T23:00:00+00:00"]:
            response = self.client.get("/replay", params={"start": start, "end": start})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["rows"][0]["timestamp"], "2025-12-15T18:00:00-05:00")
            self.assertEqual(response.json()["rows"][0]["borough"], "Queens")

    def test_invalid_query(self):
        for params in [{"limit": 501}, {"zone_id": -1}, {"start": "wrong"}, {"start": "2025-12-01T00:30:00"}, {"start": "2025-12-02T00:00:00", "end": "2025-12-01T00:00:00"}]:
            with self.subTest(params=params):
                self.assertEqual(self.client.get("/replay", params=params).status_code, 422)

    def test_monitoring_only_paired_rows(self):
        data = self.client.get("/monitoring").json()
        self.assertEqual(data["sample_observations"], 3)
        self.assertEqual(data["models"]["xgboost"]["paired_observations"], 2)
        self.assertEqual(data["models"]["xgboost"]["mae"], 1.5)
        self.assertAlmostEqual(data["models"]["xgboost"]["rmse"], 1.5811)
        self.assertEqual(data["models"]["xgboost"]["coverage_pct"], 66.6667)
        self.assertEqual(data["models"]["baseline"]["mae"], 2.5)
        self.assertEqual(data["drift_status"], "not_assessed")
        empty = self.client.get("/monitoring", params={"zone_id": 2}).json()
        self.assertEqual(empty["models"]["xgboost"]["status"], "unavailable")
        self.assertIsNone(empty["models"]["xgboost"]["mae"])

    def test_missing_or_empty_replay_never_fabricates(self):
        self.write("replay", {"schema_version": 1, "provenance": REPLAY["provenance"], "rows": []})
        self.assertEqual(self.client.get("/replay").status_code, 503)
        self.assertEqual(self.client.get("/monitoring").json()["sample_status"], "unavailable")
        (self.path / "replay.json").unlink()
        self.assertEqual(self.client.get("/replay").status_code, 503)
        self.assertEqual(self.client.get("/metrics").status_code, 200)

    def test_malformed_duplicate_and_nonfinite_data(self):
        for record in [dict(REPLAY["rows"][0], actual=-1), dict(REPLAY["rows"][0], xgboost=float("inf"))]:
            self.write("replay", dict(REPLAY, rows=[record]))
            self.assertEqual(self.client.get("/replay").status_code, 503)
        self.write("replay", dict(REPLAY, rows=[REPLAY["rows"][0], REPLAY["rows"][0]]))
        self.assertEqual(self.client.get("/replay").status_code, 503)
        (self.path / "metrics.json").write_text("invalid JSON")
        self.assertEqual(self.client.get("/metrics").status_code, 503)

    def test_naive_baseline_never_claims_trained_model(self):
        r = self.client.post("/baseline/forecast", json={"previous_observed_count": 23})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["prediction"], 23)
        self.assertEqual(r.json()["model"], "previous_hour_naive")
        self.assertEqual(self.client.post("/v1/baseline/forecast", json={"previous_observed_count": 0}).json()["prediction"], 0)
        for body in [{"previous_observed_count": -1}, {"previous_observed_count": True}, {"previous_observed_count": 1.5}, {"previous_observed_count": 1, "model": "xgboost"}]:
            self.assertEqual(self.client.post("/baseline/forecast", json=body).status_code, 422)


if __name__ == "__main__":
    unittest.main(verbosity=2)
