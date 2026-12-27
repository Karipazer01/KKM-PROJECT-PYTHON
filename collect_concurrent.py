import time
from read_row import load_csv, read_row
from check_row import check_row
from concurrent.futures import ThreadPoolExecutor

def collect_concurrent(path, sensors, config):
    """Concurrently read and validate sensor readings using multiple threads, 
    separating valid results from errors and measuring execution time."""
    results = []
    errors = []
    start = time.perf_counter()

    rows = load_csv(path)
    max_workers = config["max_workers"]
    with ThreadPoolExecutor(max_workers = max_workers) as pool:

        row_results = pool.map(lambda indexed_row: check_row(indexed_row, sensors, config), enumerate(read_row(rows), start=1))
        # enumerate creates tuples within the pool 
        # these tuples are passed directly into 'check_row'
        # don't need check_row((row_number, row), ...)
        
        for row_number, result, error in row_results:
            if error is None:
                results.append((row_number, result))
            else:
                errors.append((row_number, error))

    return results, errors, time.perf_counter() - start