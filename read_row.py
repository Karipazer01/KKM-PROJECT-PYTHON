import csv

def read_row(path):
    count = 0

    with open(path, encoding = 'latin-1') as f:
        for row in csv.DictReader(f): # DictReader: read the CSV file as a dictionary, 
                                      # where the keys are the column names and the values are the row values
            
            def count_row(count):
                return count + 1

            count = count_row(count)
            
            yield row