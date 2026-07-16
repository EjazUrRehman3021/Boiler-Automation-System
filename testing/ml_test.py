"""
ML Model Tests — Validates trained models
"""
import unittest
import joblib
import numpy as np
import pandas as pd
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

MODELS_DIR = os.path.join(PROJECT_ROOT, 'ml_models')


class TestMLModels(unittest.TestCase):
    """Tests for ML model loading, prediction, and sanity checks."""

    def setUp(self):
        self.eff_model_path = os.path.join(MODELS_DIR, 'efficiency_model.pkl')
        self.fault_model_path = os.path.join(MODELS_DIR, 'fault_model.pkl')
        self.scaler_path = os.path.join(MODELS_DIR, 'scaler.pkl')
        self.feature_file = os.path.join(MODELS_DIR, 'feature_columns.txt')

    def test_model_files_exist(self):
        """All required model files should exist."""
        self.assertTrue(os.path.exists(self.eff_model_path), "efficiency_model.pkl missing")
        self.assertTrue(os.path.exists(self.fault_model_path), "fault_model.pkl missing")
        self.assertTrue(os.path.exists(self.scaler_path), "scaler.pkl missing")
        self.assertTrue(os.path.exists(self.feature_file), "feature_columns.txt missing")

    def test_efficiency_model_loads(self):
        """Efficiency model should load without errors."""
        if not os.path.exists(self.eff_model_path):
            self.skipTest("Model not trained yet")
        model = joblib.load(self.eff_model_path)
        self.assertIsNotNone(model)

    def test_fault_model_loads(self):
        """Fault model should load without errors."""
        if not os.path.exists(self.fault_model_path):
            self.skipTest("Model not trained yet")
        model = joblib.load(self.fault_model_path)
        self.assertIsNotNone(model)

    def test_scaler_loads(self):
        """Scaler should load and have correct number of features."""
        if not os.path.exists(self.scaler_path):
            self.skipTest("Scaler not saved yet")
        scaler = joblib.load(self.scaler_path)
        self.assertIsNotNone(scaler)
        # Should have 15 features (9 sensor + 6 engineered)
        self.assertEqual(scaler.n_features_in_, 15, 
                         f"Expected 15 features, got {scaler.n_features_in_}")

    def test_efficiency_prediction_range(self):
        """Efficiency predictions should be between 0 and 100."""
        if not os.path.exists(self.eff_model_path):
            self.skipTest("Model not trained yet")

        model = joblib.load(self.eff_model_path)
        scaler = joblib.load(self.scaler_path)
        with open(self.feature_file, 'r') as f:
            feature_cols = [line.strip() for line in f.readlines()]

        # Normal operating conditions
        test_input = pd.DataFrame([{
            'temp_inlet': 30, 'temp_outlet': 185, 'temp_flue': 175,
            'pressure_steam': 7.5, 'water_level': 72,
            'fuel_flow': 2.8, 'water_flow': 11,
            'gas_smoke': 130, 'flame_status': 1,
            'temp_delta': 155, 'flue_loss_ratio': 0.946,
            'steam_fuel_ratio': 3.928, 'pressure_temp_index': 1.3875,
            'water_risk_score': 2.1, 'combustion_quality': 46.43
        }])
        test_input = test_input[feature_cols]
        scaled = scaler.transform(test_input)
        prediction = model.predict(scaled)[0]
        
        self.assertGreaterEqual(prediction, 0, "Efficiency should be >= 0")
        self.assertLessEqual(prediction, 100, "Efficiency should be <= 100")

    def test_fault_prediction_classes(self):
        """Fault predictions should be 0, 1, or 2."""
        if not os.path.exists(self.fault_model_path):
            self.skipTest("Model not trained yet")

        model = joblib.load(self.fault_model_path)
        scaler = joblib.load(self.scaler_path)
        with open(self.feature_file, 'r') as f:
            feature_cols = [line.strip() for line in f.readlines()]

        test_input = pd.DataFrame([{
            'temp_inlet': 30, 'temp_outlet': 185, 'temp_flue': 175,
            'pressure_steam': 7.5, 'water_level': 72,
            'fuel_flow': 2.8, 'water_flow': 11,
            'gas_smoke': 130, 'flame_status': 1,
            'temp_delta': 155, 'flue_loss_ratio': 0.946,
            'steam_fuel_ratio': 3.928, 'pressure_temp_index': 1.3875,
            'water_risk_score': 2.1, 'combustion_quality': 46.43
        }])
        test_input = test_input[feature_cols]
        scaled = scaler.transform(test_input)
        prediction = model.predict(scaled)[0]

        self.assertIn(prediction, [0, 1, 2], 
                      f"Fault prediction should be 0, 1, or 2 — got {prediction}")


if __name__ == '__main__':
    unittest.main(verbosity=2)
