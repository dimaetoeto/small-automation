# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy"]
# ///
import pathlib
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import apple_health_summary
import loudness_map
import multicam_offset


class Scripts(unittest.TestCase):
    def test_camera_offset(self):
        rng = np.random.default_rng(1)
        mix = (rng.normal(size=200 * 8000) * 3000).astype(np.float32)
        camera = mix[50 * 8000:150 * 8000] * 0.2 + rng.normal(size=100 * 8000).astype(np.float32) * 300
        for _, offset, peak, second in multicam_offset.offsets(mix, camera):
            self.assertAlmostEqual(offset, 50, places=3)
            self.assertGreater(peak, 1.5 * second)

    def test_loudness(self):
        quiet, loud = np.full(8000, 100), np.full(8000, 10000)
        a, b = loudness_map.levels(np.concatenate([quiet, loud]))
        self.assertAlmostEqual(b - a, 40, places=1)

    def test_health(self):
        with tempfile.NamedTemporaryFile("w", suffix=".xml") as f:
            f.write("""<HealthData><Record type="HKQuantityTypeIdentifierStepCount" unit="count" startDate="2026-01-01 10:00:00 +0100" value="100"/>
            <Record type="HKQuantityTypeIdentifierStepCount" unit="count" startDate="2026-01-03 10:00:00 +0100" value="300"/>
            <Record type="HKCategoryTypeIdentifierSleepAnalysis" startDate="2026-01-02 01:00:00 +0100" value="HKCategoryValueSleepAnalysisInBed"/></HealthData>""")
            f.flush()
            numbers, words, dates, units = apple_health_summary.summarise(f.name)
        self.assertEqual(numbers["StepCount"], [100, 300])
        self.assertEqual(dates["StepCount"], ("2026-01-01", "2026-01-03"))
        self.assertEqual(words["SleepAnalysis"]["InBed"], 1)


if __name__ == "__main__":
    unittest.main()
