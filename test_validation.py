import tempfile
import unittest
from pathlib import Path

from SensorRegistry import SensorRegistry, SENSOR_CLASSES, load_json
from collect_sequential import collect_sequential
from equivalence import aggregate_results
from file_selection import (
    sensors_path, configurations_path, readings_path, readings_faults
)


def snapshot(registry):
    """Copy the stored values of every sensor and the error list."""
    sensors_copy = {}
    for sensor_id in registry._sensors:
        # dict(...) makes an independent copy, not an alias
        sensors_copy[sensor_id] = dict(vars(registry._sensors[sensor_id]))
    return sensors_copy, list(registry.errors)


class TestValidation(unittest.TestCase):

    def setUp(self):
        """Every test starts with a new config and a new registry."""
        self.config = load_json(configurations_path, SENSOR_CLASSES.keys())
        self.registry = SensorRegistry(self.config["thresholds"])
        self.registry.load(sensors_path)

    # ---------- Invalid inputs preserve state ----------

    def test_invalid_readings_do_not_change_registry(self):
        # 1. Arrange: save the state before
        before = snapshot(self.registry)

        # 2. Act: 5 invalid rows + 1 valid row
        results, errors, _ = collect_sequential(
            readings_faults, self.registry._sensors, self.config)

        # 3. Assert: same state, invalid rows are not in the results
        self.assertEqual(snapshot(self.registry), before)
        self.assertEqual(len(errors), 5)
        self.assertEqual(results, [(6, ("E01", "2026-12-04T08:00:00", 420.0, None))])

    def test_duplicate_sensor_does_not_overwrite(self):
        sensors_before, _ = snapshot(self.registry)
        row = {"sensor_id": "T01", "sensor_type": "temperature",
               "location": "Fake-Room", "delay_ms": "9999", "enabled": "FALSE"}

        self.registry._register_row(row)

        sensors_after, errors_after = snapshot(self.registry)
        self.assertEqual(sensors_after, sensors_before)
        self.assertIn("T01 is duplicate", errors_after)

    def test_unknown_type_is_rejected_with_correct_reason(self):
        sensors_before, _ = snapshot(self.registry)
        row = {"sensor_id": "P01", "sensor_type": "pressure",
               "location": "Lab-A", "delay_ms": "100", "enabled": "TRUE"}

        self.registry._register_row(row)

        sensors_after, errors_after = snapshot(self.registry)
        self.assertEqual(sensors_after, sensors_before)
        self.assertIn("P01 has unknown type: pressure", errors_after)

    # ---------- Regression tests ----------

    def test_reference_file_has_exactly_two_alerts(self):
        """Regression: healthy readings returned False but were counted as alerts."""
        results, errors, _ = collect_sequential(
            readings_path, self.registry._sensors, self.config)

        counts = aggregate_results(results, errors)

        self.assertEqual(
            counts, {"healthy": 2, "alert": 2, "failed": 0, "skipped": 0})

    def test_short_csv_line_does_not_stop_the_batch(self):
        """Regression: a missing value column raised TypeError."""
        # 1. Arrange: temporary file, deleted even when the test fails
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "short_line.csv"
        path.write_text(
            "sensor_id,timestamp,value\n"
            "T01,2026-12-06T08:00:00\n"
            "E01,2026-12-06T08:00:00,420\n", encoding="utf-8")

        # 2. Act
        results, errors, _ = collect_sequential(
            path, self.registry._sensors, self.config)

        # 3. Assert: the bad row is reported, the good row is kept
        self.assertEqual(errors, [(1, "T01 - Missing value field")])
        self.assertEqual(len(results), 1)

    # ---------- Boundary ----------

    def test_values_on_the_limit_are_normal(self):
        cases = [("T01", 0), ("T01", 30), ("H01", 20), ("H01", 70), ("E01", 500)]
        for sensor_id, value in cases:
            with self.subTest(sensor_id=sensor_id, value=value):
                sensor = self.registry._sensors[sensor_id]
                self.assertIsNone(sensor.condition(value))


if __name__ == "__main__":
    unittest.main()
