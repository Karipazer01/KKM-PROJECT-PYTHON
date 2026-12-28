import csv

def load_csv(path):
    with open(path, encoding= 'latin-1') as f:
        return list(csv.DictReader(f))

def read_row(rows):
    for row in rows:
        yield row
