import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_DIR))

from SensorRegistry import SensorRegistry, SENSOR_CLASSES, load_json
from collect_sequential import collect_sequential
from collect_concurrent import collect_concurrent
from equivalence import aggregate_results, check_process
from file_selection import (
    sensors_path, configurations_path, readings_path, readings_faults,
    readings_extended_path
)


def copy_registry(registry):
    """Copy the stored values of every sensor and the error list."""
    sensors_copy = {}
    for sensor_id in registry._sensors:
        # dict(...) makes an independent copy, not an alias
        sensors_copy[sensor_id] = dict(vars(registry._sensors[sensor_id]))
    return sensors_copy, list(registry.errors)


def get_alert_ids(results):
    """Return the IDs of the sensors that have an alert."""
    alert_ids = []
    for row_number, result in results:
        sensor_id, timestamp, value, alert = result
        if alert is not None:
            alert_ids.append(sensor_id)
    return alert_ids


class TestValidation(unittest.TestCase):

    def setUp(self):
        """Every test starts with a new config and a new registry."""
        self.config = load_json(configurations_path, SENSOR_CLASSES.keys())
        self.registry = SensorRegistry(self.config["thresholds"])
        self.registry.load(sensors_path)
        self.sensors = self.registry._sensors

    def test_sequential_concurrent_alert_t02_h01(self):
        """Only T02 and H01 must have an alert in readings.csv."""
        seq_results, seq_errors, _ = collect_sequential(
            readings_path, self.sensors, self.config)
        con_results, con_errors, _ = collect_concurrent(
            readings_path, self.sensors, self.config)
    
        # Assert: exact alert IDs in both modes
        self.assertEqual(get_alert_ids(seq_results), ["T02", "H01"])
        self.assertEqual(get_alert_ids(con_results), ["T02", "H01"])
    
        # Assert: exact counts in both modes
        expected = {"healthy": 2, "alert": 2, "failed": 0, "skipped": 0}
        self.assertEqual(aggregate_results(seq_results, seq_errors), expected)
        self.assertEqual(aggregate_results(con_results, con_errors), expected)

    def test_threshold_values(self):
        """On the limit: no alert (None). Outside the limit: alert"""
        cases = [
            ("T01", 0, None),
            ("T01", 30, None),
            ("T01", -0.1, "TEMPERATURE ALERT"),
            ("T01", 30.1, "TEMPERATURE ALERT"),
            ("H01", 20, None),
            ("H01", 70, None),
            ("H01", 19.9, "HUMIDITY ALERT"),
            ("H01", 70.1, "HUMIDITY ALERT"),
            ("E01", 500, None),
            ("E01", 500.1, "ENERGY ALERT")
        ]
        
        # Assert: every value gives the expected result
        for sensor_id, value, expected in cases:
            with self.subTest(sensor_id=sensor_id, value=value):
                sensor = self.sensors[sensor_id]
                self.assertEqual(sensor.condition(value), expected)

    def test_disabled_sensor_is_skipped(self):
        """A disabled sensor (T05) is reported and counted as skipped."""
        results, errors, _ = collect_sequential(
            readings_extended_path, self.sensors, self.config)

        # Assert: T05 is reported and counted as skipped
        self.assertIn((7, "Sensor T05 is disabled."), errors)
        counts = aggregate_results(results, errors)
        self.assertEqual(counts["skipped"], 1)

    def test_t99_timeout_does_not_stop_other_readings(self):
        """T99 is too slow and fails, but the other valid rows are kept."""
        results, errors, _ = collect_concurrent(
            readings_extended_path, self.sensors, self.config)

        # Assert: T99 fails, the 6 valid rows are kept
        self.assertIn((8, "Sensor T99 delay 1.6s exceeds timeout 1.0s."), errors)
        self.assertEqual(len(results), 6)

    def test_invalid_readings_do_not_change_registry(self):
        """Each invalid row gives the correct error and the registry stays the same."""
        # Save the state before
        before = copy_registry(self.registry)

        # 5 invalid rows + 1 valid row
        results, errors, _ = collect_sequential(
            readings_faults, self.sensors, self.config)

        # Assert: every invalid row has the correct error message
        expected_errors = [
            (1, "T01 - Invalid value format: not-a-number"),
            (2, "H01 - Invalid timestamp format: bad-date"),
            (3, "Sensor UNKNOWN not found in registry."),
            (4, "Sensor T05 is disabled."),
            (5, "Sensor T99 delay 1.6s exceeds timeout 1.0s.")
        ]
        self.assertEqual(errors, expected_errors)

        # Assert: only the valid row is in the results, same state
        self.assertEqual(results, [(6, ("E01", "2026-12-04T08:00:00", 420.0, None))])
        self.assertEqual(copy_registry(self.registry), before)

    def test_short_csv_line_does_not_stop_the_batch(self):
        """A missing value column raised TypeError."""
        # Create temporary file, deleted even when the test fails
        folder = tempfile.TemporaryDirectory() 
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "short_line.csv"
        path.write_text(
            "sensor_id,timestamp,value\n"
            "T01,2026-12-06T08:00:00\n"
            "E01,2026-12-06T08:00:00,420\n", encoding="utf-8")

        results, errors, _ = collect_sequential(path, self.sensors, self.config)

        # Assert: the bad row is reported, the good row is kept
        self.assertEqual(errors, [(1, "T01 - Missing value field")])
        self.assertEqual(len(results), 1)

    def test_every_row_is_handled_exactly_once(self):
        """Both modes handle every row of each file exactly once."""
        cases = [(readings_path, 4), (readings_extended_path, 8), (readings_faults, 6)]
        for path, expected_total in cases:
            with self.subTest(file=path.name):
                seq_results, seq_errors, _ = collect_sequential(
                    path, self.sensors, self.config)
                con_results, con_errors, _ = collect_concurrent(
                    path, self.sensors, self.config)

                # Assert: check_process raises AssertionError if a row is lost or repeated, so this test FAILS (not only a print)
                total = check_process(
                    path, seq_results, seq_errors, con_results, con_errors)
                self.assertEqual(total, expected_total)

    def test_lost_or_repeated_row_fails_the_check(self):
        """check_process must raise AssertionError if a row is lost or repeated."""
        results, errors, _ = collect_sequential(
            readings_path, self.sensors, self.config)

        # Create one list without the first row, one with it twice
        lost = results[1:]
        repeated = results + [results[0]]

        # Assert: check_process must raise AssertionError in each mode
        for wrong in [lost, repeated]:
            with self.assertRaises(AssertionError):
                check_process(readings_path, wrong, errors, results, errors)
            with self.assertRaises(AssertionError):
                check_process(readings_path, results, errors, wrong, errors)

if __name__ == "__main__":
    unittest.main()
