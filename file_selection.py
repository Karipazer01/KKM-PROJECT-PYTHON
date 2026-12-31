from pathlib import Path


# The input files are in the same folder as main.py.
PROJECT_DIR = Path(__file__).resolve().parent
sensors_path = PROJECT_DIR / "sensors.csv"
configurations_path = PROJECT_DIR / "config.json"
readings_path = PROJECT_DIR / "readings.csv"
readings_faults = PROJECT_DIR / "readings_faults.csv"
benchmark = PROJECT_DIR / "readings_benchmark.csv"
readings_extended_path = PROJECT_DIR / "readings_extended.csv"


# E10 - Dataset selection
def select_file():
    """
            Prompt the user to select a sensor readings dataset.
        
            Returns a tuple containing the dataset name and its corresponding file path.
    """
    files = {'faulty':('faulty readings',readings_faults),
            'benchmark':('benchmark',benchmark),
            'extended':('extended readings',readings_extended_path),
            'readings':('readings',readings_path)
            }
    while True:
        selected_input = input('Select the sensor file:\n1. Faulty\n2. Benchmark\n3. Extended\n4. Readings\n').strip().lower()

        selected_input = {"1": "faulty", "2": "benchmark", "3": "extended", "4": "readings"}.get(selected_input, selected_input)

        if selected_input in files:
            return files[selected_input]

        print('Incorrect entry. Try again')
