import csv

def read_row(path):
    """Open the CSV file and yield its rows one by one."""
    with open(path, encoding= 'latin-1') as f:
        rows = csv.DictReader(f)

        for row in rows:
            yield row
