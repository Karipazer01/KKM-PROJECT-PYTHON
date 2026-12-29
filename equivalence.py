from read_row import load_csv, read_row


# E07 - Safe results
def aggregate_results (results,errors):

  counts = {
      "healthy" : 0,
      "alert" : 0,
      "failed" : 0,
      "skipped" : 0
           }

  for _,result in results:
    sensor_id,timestamp,value,alert = result

    if alert:
      counts['alert']+=1
    else:
      counts['healthy']+=1

  for _,error in errors:
    if 'disabled' in error.lower():
      counts['skipped']+=1
    else:
      counts['failed']+=1

  return counts


def check_process (filepath,seq_results,seq_errors,con_results,con_errors):
    """Every row number (1..N) must be handled exactly once in each mode."""

    rows = load_csv(filepath)
    total_input = sum(1 for _ in read_row(rows))
    expected_indices = set(range(1,total_input+1)) 

    seq_indices = [row_number for row_number, _ in seq_results] + [row_number for row_number, _ in seq_errors]
    con_indices = [row_number for row_number, _ in con_results] + [row_number for row_number, _ in con_errors]
    
    
    assert set(seq_indices) == expected_indices and len(seq_indices) == total_input,'Sequential did not treat every index once'

    assert set(con_indices) == expected_indices and len(con_indices) == total_input,'Concurrent did not treat every index once'

    return total_input

   
  
