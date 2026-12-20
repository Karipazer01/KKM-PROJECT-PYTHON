import time
from read_row import read_row
from check_row import check_row

def collect_sequential(path, sensors, config):
    results = []
    errors = []
    start = time.perf_counter()

    rows = list(read_row(path))
    for row_number, row in enumerate(rows):
        row_number, result, error = check_row((row_number, row), sensors, config)
        if error is None:
            results.append((row_number, result)) # list.append() takes exactly one argument --> use ((a, b))
        else:
            errors.append((row_number, error))

    return results, errors, time.perf_counter() - start