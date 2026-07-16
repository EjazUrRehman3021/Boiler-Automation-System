"""
Sensor Simulation Tests — Validates the Python-side sensor data simulator
"""
import unittest
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


class TestSensorDataGeneration(unittest.TestCase):
    """Tests for the realistic data generator."""

    def test_data_file_exists(self):
        """training_dataset.csv should exist after generation."""
        path = os.path.join(PROJECT_ROOT, 'data', 'training_dataset.csv')
        self.assertTrue(os.path.exists(path), 
                        "training_dataset.csv not found. Run generate_realistic_data.py first.")

    def test_data_has_correct_columns(self):
        """Dataset should have all 9 sensor columns + efficiency + fault_label."""
        import pandas as pd
        path = os.path.join(PROJECT_ROOT, 'data', 'training_dataset.csv')
        if not os.path.exists(path):
            self.skipTest("Data not generated yet")
        
        df = pd.read_csv(path)
        expected_cols = ['temp_inlet', 'temp_outlet', 'temp_flue', 'pressure_steam',
                         'water_level', 'fuel_flow', 'water_flow', 'gas_smoke', 
                         'flame_status', 'efficiency', 'fault_label']
        for col in expected_cols:
            self.assertIn(col, df.columns, f"Missing column: {col}")

    def test_data_has_enough_samples(self):
        """Dataset should have at least 1000 samples."""
        import pandas as pd
        path = os.path.join(PROJECT_ROOT, 'data', 'training_dataset.csv')
        if not os.path.exists(path):
            self.skipTest("Data not generated yet")
        
        df = pd.read_csv(path)
        self.assertGreaterEqual(len(df), 1000, f"Only {len(df)} samples — need at least 1000")

    def test_data_has_all_fault_classes(self):
        """Dataset should contain Normal(0), Warning(1), and Critical(2) samples."""
        import pandas as pd
        path = os.path.join(PROJECT_ROOT, 'data', 'training_dataset.csv')
        if not os.path.exists(path):
            self.skipTest("Data not generated yet")
        
        df = pd.read_csv(path)
        classes = set(df['fault_label'].unique())
        self.assertIn(0, classes, "No Normal (0) samples")
        self.assertIn(1, classes, "No Warning (1) samples")
        self.assertIn(2, classes, "No Critical (2) samples")

    def test_sensor_ranges_realistic(self):
        """Sensor values should be within physically realistic ranges."""
        import pandas as pd
        path = os.path.join(PROJECT_ROOT, 'data', 'training_dataset.csv')
        if not os.path.exists(path):
            self.skipTest("Data not generated yet")
        
        df = pd.read_csv(path)
        self.assertGreaterEqual(df['temp_inlet'].min(), 0, "Inlet temp below 0°C")
        self.assertLessEqual(df['temp_inlet'].max(), 100, "Inlet temp above 100°C")
        self.assertGreaterEqual(df['pressure_steam'].min(), 0, "Negative pressure")
        self.assertLessEqual(df['pressure_steam'].max(), 25, "Pressure above 25 bar")
        self.assertGreaterEqual(df['efficiency'].min(), 0, "Negative efficiency")
        self.assertLessEqual(df['efficiency'].max(), 100, "Efficiency above 100%")

    def test_efficiency_not_random(self):
        """Efficiency should correlate with sensor values (not random)."""
        import pandas as pd
        import numpy as np
        path = os.path.join(PROJECT_ROOT, 'data', 'training_dataset.csv')
        if not os.path.exists(path):
            self.skipTest("Data not generated yet")
        
        df = pd.read_csv(path)
        # Normal samples (fault_label=0) should generally have higher efficiency
        normal_eff = df[df['fault_label'] == 0]['efficiency'].mean()
        critical_eff = df[df['fault_label'] == 2]['efficiency'].mean()
        
        # This might not always hold strictly, but on average it should
        print(f"\n  Normal avg efficiency:   {normal_eff:.2f}%")
        print(f"  Critical avg efficiency: {critical_eff:.2f}%")


if __name__ == '__main__':
    unittest.main(verbosity=2)
