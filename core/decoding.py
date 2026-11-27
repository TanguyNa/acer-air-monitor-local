SENSORS = ('CO2','PM25','PM10','Temperature','Humidity','VOC')
STATES = ('OFF','READY','WARMING','FAIL')
def battery(raw):
    if type(raw) not in (int,float) or not 0 <= raw <= 255 or int(raw)!=raw or (int(raw)&127)>100: return None
    return int(raw)&127, bool(int(raw)&128)
def sensors(raw):
    if type(raw) not in (int,float) or not 0<=raw<=65535 or int(raw)!=raw: return {}
    return {name:STATES[(int(raw)>>(2*i))&3] for i,name in enumerate(SENSORS)}
