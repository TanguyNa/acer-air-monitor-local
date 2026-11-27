import time
import math

def validate(data, enabled=True):
    if not isinstance(data, dict):
        return ['Expected measurement object']
    limits = {'TICK': (1577836800, time.time()+300), 'IAQ': (0,500), 'PM25': (0,2000), 'PM10': (0,2000), 'CO2': (0,10000), 'VOC': (0,60000), 'TEMP': (-4000,8500), 'HUM': (0,100), 'LUX': (0,200000), 'SS': (0,65535), 'BAT': (0,65535)}
    errors = []
    for key, (lo, hi) in limits.items():
        v = data.get(key)
        if type(v) not in (int,float) or not math.isfinite(v):
            errors.append(f'{key}: missing or invalid')
        elif (enabled or key == 'TICK') and not lo <= v <= hi:
            errors.append(f'{key}: {v} out of range')
    return errors
