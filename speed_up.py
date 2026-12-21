# E09 - Benchmark comparison
#comparing execution time
def speed_up(seq_time,con_time):
    if con_time > 0:

        speed_up_value = seq_time/con_time
        print(f'The execution time of the sequential mode is {seq_time} \nThe execution time of the concurrent mode is {con_time}')

        if speed_up_value == 1:
          print('No difference')

        elif speed_up_value < 1:
          print(f'The sequential mode is faster by {round(1/speed_up_value,0)} times')

        else:
          print(f'The concurrent is faster by {round(speed_up_value,0)} times')

    else:
      print('Speedup cannot be calculated')
