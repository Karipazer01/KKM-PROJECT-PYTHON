import time
from datetime import datetime
import math

def check_row(indexed_row, sensors, config):
    """Check one row: sensor exists, sensor enabled, timestamp present and valid, 
    value present and finite, delay within timeout. Then return the alert.
    Returns (row_number, result, None) or (row_number, None, error)."""
    row_number, row = indexed_row # unpack tuple

    # check if sensor exists and is enabled
    sensor_id = row['sensor_id']

    if sensor_id not in sensors:
        return row_number, None, f"Sensor {sensor_id} not found in registry."

    sensor = sensors[sensor_id]

    if not sensor._enabled:
        return row_number, None, f"Sensor {sensor_id} is disabled."    

    # check timestamp
    if row['timestamp'] is None:
            return row_number, None, f"{sensor_id} - Missing timestamp field"
    
    try:
        timestamp = datetime.fromisoformat(row["timestamp"])
    except ValueError:
        return row_number, None, f"{sensor_id} - Invalid timestamp format: {row['timestamp']}"

    # check value
    if row['value'] is None:
            return row_number, None, f"{sensor_id} - Missing value field"
    
    try:
        value = float(row['value'])

        if not math.isfinite(value):
            return row_number, None, f"{sensor_id} - Invalid value: {row['value']}"

    except ValueError:
        return row_number, None, f"{sensor_id} - Invalid value format: {row['value']}"

    # check timeout
    timeout = config['timeout_seconds']
    delay_seconds = sensor._delays_ms / 1000 # convert from ms to s

    if delay_seconds > timeout:
        return row_number, None, f"Sensor {sensor_id} delay {delay_seconds}s exceeds timeout {timeout}s."

    time.sleep(delay_seconds)

    # check alert
    alert = sensor.condition(value)
    
    return row_number, (sensor_id, row['timestamp'], value, alert), None