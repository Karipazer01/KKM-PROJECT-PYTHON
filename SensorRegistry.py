#!/usr/bin/env python
# coding: utf-8

# In[1]:


# get_ipython().system('pip install pandas')


# In[2]:


import pandas as pd
import json
import math


# In[3]:


sensors_path = r"D:\Master\Programming in Python\ENG_STUDENT_FINAL\SHARED_DATA\sensors.csv"
configurations_path = r"D:\Master\Programming in Python\ENG_STUDENT_FINAL\SHARED_DATA\config.json"
readings_path = r"D:\Master\Programming in Python\ENG_STUDENT_FINAL\SHARED_DATA\readings.csv"
readings_faults = r"D:\Master\Programming in Python\ENG_STUDENT_FINAL\SHARED_DATA\readings_faults.csv"
benchmark = r"D:\Master\Programming in Python\ENG_STUDENT_FINAL\SHARED_DATA\readings_benchmark.csv"
readings_extended_path = r"D:\Master\Programming in Python\ENG_STUDENT_FINAL\SHARED_DATA\readings_extended.csv"


# In[4]:


from abc import ABC, abstractmethod
class Sensor(ABC):
    def __init__(self,sensor_id,location,delay_ms,enabled,low,high):
        self._sensor_id = sensor_id
        self._location = location
        self._delays_ms = delay_ms
        self._enabled = enabled
        self._low = low
        self._high = high
    @abstractmethod
    def condition(self,value):
        pass
class TemperatureSensor(Sensor):
    sensor_type='temperature'
    def condition(self,value):
        return is_out_of_range(value,self._low,self._high)
class HumiditySensor(Sensor):
    sensor_type='humidity'
    def condition(self,value):
        if is_out_of_range(value,self._low,self._high):
            return 'ALERTA HUMEDAD'
            
class EnergySensor(Sensor):
    sensor_type='energy'
    def condition(self,value):
        return value > self._high



# In[5]:


SENSOR_CLASSES = {
    'temperature':TemperatureSensor,
    'humidity': HumiditySensor,
    'energy':EnergySensor
}
class ConfigurationErrors(Exception):
    'Error in the configuration'


# In[6]:


#required is the keys in SENSOR CLASSES
def load_json(path:str,required_keys)->dict:
    with open(path,encoding='utf-8') as f:
        configuration = json.load(f)
    #MAX_WORKERS
    workers = configuration.get("max_workers")
    if not isinstance(workers,int) or isinstance(workers, bool) or workers<0:
        raise ConfigurationErrors(f'Max workers is invalid:{workers}!!')
    timeout = configuration.get("timeout_seconds")
    if (not isinstance(timeout,(int,float)) or isinstance(timeout, bool)or 
        not math.isfinite(timeout) or timeout<0):
        raise ConfigurationErrors(f'timeout_second is invalid:{timeout} !!')
    thresholds = configuration.get("thresholds")
    for sensor_type in required_keys:
        if sensor_type not in thresholds:
            raise ConfigurationErrors(f'{sensor_type} not match with{thresholds}')
    return configuration
config=load_json(configurations_path, SENSOR_CLASSES.keys())


# In[7]:


def is_out_of_range(value, low, high):
    """Pura: True si value cae fuera de [low, high]. Los límites pueden ser None."""
    if low is not None and value < low:
        return True
    if high is not None and value > high:
        return True
    return False


# In[8]:


class SensorRegistry:
    def __init__(self,thresholds):
        self._sensors = {}
        self.errors=[]
        self._thresholds = thresholds
    def load(self,path):
        df=pd.read_csv(path, encoding='latin-1', dtype=str)
        #iterrow me devuelve el index,contenido de fila
        for _,row in df.iterrows():
            self._register_row(row)
            

    def _register_row(self,row):
        sensor_id=row['sensor_id']
        cls = SENSOR_CLASSES.get(row['sensor_type'])
        if sensor_id in self._sensors or cls is None:
            if sensor_id in self._sensors and cls is None:
                self.errors.append(f"{sensor_id} is duplicate and is different sensor : {row['sensor_type']}")
            else:
                self.errors.append(f'{sensor_id} is duplicate')
            return
            
        if cls is None:
            self.errors.append(f"{sensor_id} is not part of sensors,:{row['sensor_type']}!")
            return
        enabled = row['enabled'].strip().upper()=='TRUE'
        if not enabled:
            self.errors.append(f"{sensor_id} is disable, location: {row['location']} ")
        #creo el objeto de la clase y defino su tipo
        limits = self._thresholds[row['sensor_type']]
        self._sensors[sensor_id]= cls(
            sensor_id= sensor_id,
            location= row['location'],
            delay_ms=int(row['delay_ms']),
            enabled= enabled,
            low = limits.get("min"),
            high = limits.get("max")
        )


# In[9]:


config=load_json(configurations_path, SENSOR_CLASSES.keys())
registry = SensorRegistry(config["thresholds"])
registry.load(sensors_path)
prueba = registry._sensors["H01"]
print(prueba.condition(50)) 
print(registry.errors)
print(config)

