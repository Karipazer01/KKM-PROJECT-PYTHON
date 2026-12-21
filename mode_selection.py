from collect_sequential import collect_sequential
from collect_concurrent import collect_concurrent


# E10 - Execution mode selection
def mode_selection(selected_path, registry, config):
    modes = ['sequential','concurrent']

    while True:

      mode = input('Select the execution mode:\n1. Sequential\n2. Concurrent\n').strip().lower()

      mode = {"1": "sequential", "2": "concurrent"}.get(mode, mode)

      if mode in modes:
          break

      print('Incorrect entry. Try again')

    print('\n')
    if mode == 'sequential':
      return mode,collect_sequential(selected_path,registry._sensors,config)

    else:
      return mode,collect_concurrent(selected_path,registry._sensors,config)
