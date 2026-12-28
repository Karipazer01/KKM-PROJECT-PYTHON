import csv

def load_csv(path):
    with open(path, encoding= 'latin-1') as f:
        return list(csv.DictReader(f))

def count_row(count):
    return count + 1


def read_row(rows):
    count = 0

    for row in rows:
        count = count_row(count)
        yield count, row

# Pure function just generate results based on its input, does not depends on external state and cause side efects.
# Pure function: def count_row()
# Determinism: If the same input is passed to a function multiple times, does the function always return the same output?
# - Deterministic: yes, the same input always gives the same output
# External state: Does the function depend on anything outside of the inputs passed into it?
# - External state: no, it only uses its parameter 'count'
# - Side effects: none
# Testability: Can you unit-test it without touching the filesystem?
# - Testability: yes, without touching the filesystem
