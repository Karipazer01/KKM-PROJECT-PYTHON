from SensorRegistry import SensorRegistry, SENSOR_CLASSES, load_json
from read_row import read_row
from check_row import check_row
from collect_sequential import collect_sequential
from collect_concurrent import collect_concurrent
from equivalence import aggregate_results, check_process
from assertion import assert_results
from reporting import generate_file,benchmark_report
from file_selection import (
    sensors_path, configurations_path, readings_extended_path,
    readings_path, readings_faults, benchmark, select_file
)
from mode_selection import mode_selection


def main():
    # Load configuration and register sensors
    config = load_json(configurations_path, SENSOR_CLASSES.keys())
    registry = SensorRegistry(config["thresholds"])
    registry.load(sensors_path)



    # E10* - File selection
    file_name,file_path = select_file()
    mode, (results, errors, execution_time) = mode_selection(file_path, registry, config)

    
    print(f'E01 Sensor Registration and E02 OPP model{list(registry._sensors.keys())}')
    print(f'Errors from the registry: {registry.errors}')


    # E03 - Sequential collection
    print('\n')
    print("E03 - SEQUENTIAL COLLECTION")
    seq_results, seq_errors, seq_time = collect_sequential(readings_path, registry._sensors, config)

    for result in seq_results:
        print(result)
    for error in seq_errors:
        print(error)
    print(seq_time)


    # E04 - Concurrent collection
    print('\n')
    print("E04 - CONCURRENT COLLECTION")
    con_results, con_errors, con_time = collect_concurrent(readings_path, registry._sensors, config)

    for result in con_results:
        print(result)
    for error in con_errors:
        print(error)
    print(con_time)


    # E05 - Alert rules
    print('\n')
    print("E05 - ALERT RULES")
    t = registry._sensors['T01']
    h = registry._sensors['H01']
    e = registry._sensors['E01']

    print(t.condition(-10))
    print(h.condition(80))
    print(e.condition(520))


    # E06 - Error recovery
    print('\n')
    print("E06 - ERROR RECOVERY")
    failures = read_row(readings_faults)
    for row_number, row in enumerate(failures, start=1):
        row_number, result, error = check_row((row_number, row), registry._sensors, config)

        print(f"{row_number} - Result:", result)
        print(f"{row_number} - Error:", error)


    # E07 - Safe results
    print('\n')
    print("E07 - SAFE RESULTS")
    total_input = check_process(readings_path,seq_results,seq_errors,con_results,con_errors)
    assert_results(seq_results,seq_errors,con_results,con_errors,total_input)


    # E08 - Reports
    print('\n')
    print("E08 - REPORTS")
    seq_counts = aggregate_results(seq_results,seq_errors)
    con_counts = aggregate_results(con_results,con_errors)

    #This was for creating the sequential and concurrent reports, but it is commented out because it was not requested in the assignment.
    #seq_report = generate_file(seq_results,seq_errors,seq_counts,"sequential_report")
    #con_report = generate_file(con_results,con_errors,con_counts,"concurrent_report")


    # E09 - Benchmark
    #Using both modes to work on the benchmark file
    print('\n')
    print("E09 - BENCHMARK")

    b_seq_results,b_seq_errors,b_seq_time = collect_sequential(benchmark,registry._sensors,config)
    b_con_results,b_con_errors,b_con_time = collect_concurrent(benchmark,registry._sensors,config)

    total = check_process(benchmark, b_seq_results, b_seq_errors, b_con_results, b_con_errors)
    assert_results(b_seq_results, b_seq_errors, b_con_results, b_con_errors, total)
    
    #This was for creating the benchmark report, but it is commented out because it was not requested in the assignment.
    #benchmark_report(b_seq_time, b_con_time, total)

    # E10 - Runnable demo
    print('\n')
    print("E10 - RUNNABLE DEMO")

    print(f'Mode:{mode}')

    print('\nResults:')
    for result in results:
        print(result)
        print('\n')

    print("\nErrors:")
    for error in errors:
        print(error)
        print('\n')

    print(f"\nTime: {execution_time:.2f}s")


    counts = aggregate_results(results,errors)
    generate_file(results,errors,counts,f'{file_name}_{mode}')


if __name__ == "__main__":
    main()
