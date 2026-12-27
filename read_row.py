import csv

# Not a pure function generator, here is a pure function in generator
# def read_row(path):
#     count = 0

#     with open(path, encoding = 'latin-1') as f:
#         for row in csv.DictReader(f): # DictReader: read the CSV file as a dictionary, 
#                                       # where the keys are the column names and the values are the row values
            
#             def count_row(count):
#                 return count + 1

#             count = count_row(count)
            
#             yield row

# Pure function just generate results based on its input, does not depends on external state and cause side efects.
# Determinism: If the same input is passed to a function multiple times, does the function always return the same output?
# - Deterministic, because the content of csv file does not change
# External state: Does the function depend on anything outside of the inputs passed into it?
# - For the def count_row(), it uses the variable 'count' outside the function, if this variable is changed, it will affect the result of the function
# - Has external dependency
# Testability: Can you unit-test it without touching the filesystem?
# - Depends on filesystem, cannot simply provide an input and check the output

def load_csv(path):
    with open(path, encoding= 'latin-1') as f:
        return list(csv.DictReader(f))

def read_row(rows):
    for row in rows:
        yield row
