import time
from read_row import load_csv, read_row
from check_row import check_row

def collect_sequential(path, sensors, config):
    """Sequentially read, validate, and collect sensor readings, 
    separating valid results from errors and measuring execution time."""
    results = []
    errors = []
    start = time.perf_counter()

    rows = load_csv(path)
    for row_number, row in enumerate(read_row(rows), start=1):
        row_number, result, error = check_row((row_number, row), sensors, config)
        if error is None:
            results.append((row_number, result)) # list.append() takes exactly one argument --> use ((a, b))
        else:
            errors.append((row_number, error))

    return results, errors, time.perf_counter() - start