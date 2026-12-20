import csv

def read_row(path):
    with open(path, encoding = 'latin-1') as f:
        for row in csv.DictReader(f): # DictReader: read the CSV file as a dictionary, 
                                      # where the keys are the column names and the values are the row values
            
            def add_one(x):
                return x + 1
            
            yield row