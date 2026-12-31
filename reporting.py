import json


# E08 - Reports
#Creating json file : Export sorted readings, alerts, failure details and healthy/alert/failed/skipped counts .

def generate_file(results,errors,counts,filename):
  """
    Generate a JSON report containing sorted readings, alerts, errors, and counts.

    Returns the report as a dictionary.
  """
  readings = []
  alerts = []
  failures = []

  for row_number,(sensor_id,timestamp, value, alert) in sorted(results): #tuple unpacking

    reading = {
        "row":row_number,
        "sensor_id":sensor_id,
        "timestamp":timestamp,
        "value":value,
        "status": "alert" if alert else "healthy",
        "alert":alert,
    }

    readings.append(reading)

  # readings sorted in row order: 1,2,3 ......
  readings.sort(key=lambda r: r["row"])

  alerts = [alert for alert in readings if alert["status"] == "alert"]

  #errors sorted in row order
  for row_number, error in sorted(errors,key=lambda e: e[0]):
    failures.append({
        "row": row_number,
        "error": error
    })

  #report details
  report = {
        "readings":readings,
        "alerts":alerts,
        "errors":failures,
        "counts":counts
    }


  with open(filename + ".json", mode = "w", encoding = "utf-8") as file:
    json.dump(report,file,indent=4)

  return report

def benchmark_report(seq_time, con_time, total_input):
    """
       Generates a benchmark report.

       Returns a dictionary containing the dataset, total rows, sequential time,
       concurrent time, and speedup factor.
    """

    report = {
        "dataset": "readings_benchmark.csv",
        "total_rows": total_input,
        "sequential_time_seconds": seq_time,
        "concurrent_time_seconds": con_time,
        "speedup": round(seq_time / con_time, 4) if con_time > 0 else None
    }

    with open("benchmark_times.json", "w") as file:
        json.dump(report, file, indent=4)

    return report