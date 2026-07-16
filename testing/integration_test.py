"""
Integration Test — Full Pipeline Test
Tests the complete flow: Data → Clean → Features → Scale → Predict
"""
import unittest
import os
import sys
import numpy as np
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from preprocessing.clean_data import clean_sensor_data
from preprocessing.feature_engineering import engineer_features


class TestFullPipeline(unittest.TestCase):
    """Test the complete data pipeline end-to-end."""

    def setUp(self):
        """Sample sensor data simulating ESP32 payload."""
        self.normal_data = {
            'temp_inlet': 30, 'temp_outlet': 185, 'temp_flue': 175,
            'pressure_steam': 7.5, 'water_level': 72,
            'fuel_flow': 2.8, 'water_flow': 11,
            'gas_smoke': 130, 'flame_status': 1
        }
        self.faulty_data = {
            'temp_inlet': 45, 'temp_outlet': 340, 'temp_flue': 380,
            'pressure_steam': 16, 'water_level': 12,
            'fuel_flow': 5.5, 'water_flow': 3,
            'gas_smoke': 700, 'flame_status': 0
        }
        self.dirty_data = {
            'temp_inlet': 30, 'temp_outlet': 185, 'temp_flue': 175,
            'pressure_steam': -5,   # Invalid
            'water_level': 150,     # Over 100%
            'fuel_flow': None,      # Missing
            'water_flow': 10,
            'gas_smoke': 120,
            'flame_status': 1
        }

    def test_cleaning_fixes_outliers(self):
        """Clean data should clamp invalid values."""
        cleaned = clean_sensor_data(self.dirty_data)
        self.assertGreaterEqual(cleaned['pressure_steam'], 0, "Pressure should not be negative")
        self.assertLessEqual(cleaned['water_level'], 100, "Water level should not exceed 100%")
        self.assertIsNotNone(cleaned['fuel_flow'], "Missing fuel_flow should be filled")

    def test_feature_engineering_adds_columns(self):
        """Feature engineering should add derived features."""
        result = engineer_features(self.normal_data)
        expected_features = ['temp_delta', 'flue_loss_ratio', 'steam_fuel_ratio',
                             'pressure_temp_index', 'water_risk_score', 'combustion_quality']
        for feat in expected_features:
            self.assertIn(feat, result, f"Missing engineered feature: {feat}")

    def test_temp_delta_calculation(self):
        """temp_delta should be outlet - inlet."""
        result = engineer_features(self.normal_data)
        expected_delta = self.normal_data['temp_outlet'] - self.normal_data['temp_inlet']
        self.assertAlmostEqual(result['temp_delta'], expected_delta, places=1)

    def test_full_pipeline_normal(self):
        """Normal data should flow through entire pipeline without errors."""
        cleaned = clean_sensor_data(self.normal_data)
        enriched = engineer_features(cleaned)
        self.assertIsInstance(enriched, dict)
        self.assertGreater(len(enriched), len(self.normal_data))

    def test_full_pipeline_faulty(self):
        """Faulty data should also process without crashing."""
        cleaned = clean_sensor_data(self.faulty_data)
        enriched = engineer_features(cleaned)
        self.assertIsInstance(enriched, dict)

    def test_ml_prediction_if_models_exist(self):
        """If trained models exist, test a full prediction."""
        import joblib
        model_path = os.path.join(PROJECT_ROOT, 'ml_models', 'efficiency_model.pkl')
        scaler_path = os.path.join(PROJECT_ROOT, 'ml_models', 'scaler.pkl')
        feature_file = os.path.join(PROJECT_ROOT, 'ml_models', 'feature_columns.txt')

        if not all(os.path.exists(p) for p in [model_path, scaler_path, feature_file]):
            self.skipTest("Models not trained yet. Run train_models.py first.")

        # Load
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)
        with open(feature_file, 'r') as f:
            feature_cols = [line.strip() for line in f.readlines()]

        # Pipeline
        cleaned = clean_sensor_data(self.normal_data)
        enriched = engineer_features(cleaned)
        df = pd.DataFrame([enriched])
        for col in feature_cols:
            if col not in df.columns:
                df[col] = 0
        df = df[feature_cols]

        # Predict
        scaled = scaler.transform(df)
        prediction = model.predict(scaled)[0]

        self.assertIsInstance(prediction, (float, np.floating))
        self.assertGreaterEqual(prediction, 0, "Efficiency should be >= 0")
        self.assertLessEqual(prediction, 100, "Efficiency should be <= 100")
        print(f"\n  [SUCCESS] Predicted efficiency for normal data: {prediction:.2f}%")


if __name__ == '__main__':
    unittest.main(verbosity=2)
