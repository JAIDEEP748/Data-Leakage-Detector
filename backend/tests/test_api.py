import io
import os
import tempfile
import unittest

from app import create_app
from ml.feature_engineering import build_features


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app()
        self.app.config.update(
            TESTING=True,
            UPLOAD_FOLDER=os.path.join(self.temp_dir.name, "uploads"),
            REPORT_FOLDER=os.path.join(self.temp_dir.name, "reports"),
        )
        os.makedirs(self.app.config["UPLOAD_FOLDER"], exist_ok=True)
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def upload_csv(self, name, contents):
        return self.client.post(
            "/api/upload",
            data={"file": (io.BytesIO(contents.encode("utf-8")), name)},
            content_type="multipart/form-data",
        )

    def test_target_selection_and_leakage_signal(self):
        response = self.upload_csv(
            "sample.csv",
            "feature,target,target_copy\n1,0,0\n2,1,1\n3,0,0\n4,1,1\n",
        )
        self.assertEqual(response.status_code, 200)
        filename = response.get_json()["filename"]

        columns = self.client.post("/api/columns", json={"filename": filename})
        self.assertEqual(columns.get_json()["columns"], ["feature", "target", "target_copy"])

        analysis = self.client.post("/api/predict", json={"filename": filename, "target_column": "target"})
        self.assertEqual(analysis.status_code, 200)
        payload = analysis.get_json()
        self.assertEqual(payload["target_column"], "target")
        self.assertGreaterEqual(payload["leakage_score"], 0.5)
        self.assertIn("Potential target leakage or contamination detected", payload["leakage_reasons"])

    def test_duplicate_count_uses_original_dataset(self):
        response = self.upload_csv("duplicates.csv", "feature,target\n1,0\n1,0\n2,1\n")
        filename = response.get_json()["filename"]
        analysis = self.client.post("/api/predict", json={"filename": filename, "target_column": "target"})
        self.assertEqual(analysis.status_code, 200)
        self.assertEqual(analysis.get_json()["duplicate_rows"], 2)

    def test_target_is_preserved_during_cleaning(self):
        import pandas as pd
        cleaned = build_features(pd.DataFrame({"feature": [1, 2, 3], "target": [0, 1, 0]}), target_column="target")
        self.assertIn("target", cleaned.columns)

    def test_rejects_unsafe_filename(self):
        response = self.client.post("/api/predict", json={"filename": "../app.py"})
        self.assertEqual(response.status_code, 404)

    def test_rejects_unknown_target_column(self):
        response = self.upload_csv("target.csv", "feature,target\n1,0\n2,1\n")
        filename = response.get_json()["filename"]
        analysis = self.client.post("/api/predict", json={"filename": filename, "target_column": "unknown"})
        self.assertEqual(analysis.status_code, 400)

        report = self.client.post("/api/cleaned/report", json={"filename": filename, "target_column": "unknown"})
        self.assertEqual(report.status_code, 400)


if __name__ == "__main__":
    unittest.main()
