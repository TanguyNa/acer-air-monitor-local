from core.decoding import battery, sensors
import json, os, re, logging, threading, time
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import quote

FIELDS = {'TEMP':('Temperature','Number:Temperature','temperature','°C'), 'HUM':('Humidity','Number:Dimensionless','humidity','%'), 'CO2':('CO2','Number','carbon_dioxide','ppm'), 'PM25':('PM25','Number','pm25','µg/m³'), 'PM10':('PM10','Number','pm10','µg/m³'), 'IAQ':('IAQ','Number',None,None), 'VOC':('VOC','Number',None,None), 'LUX':('Lux','Number:Illuminance','illuminance','lx'), 'BAT':('BatteryRaw','Number',None,None), 'SS':('SS','Number',None,None)}
def values(m):
    return {k: m[k]/100 if k=='TEMP' else m[k] for k in FIELDS}
def request(url, method='GET', data=None, token=None, content_type='application/json'):
    headers={'Content-Type':content_type}
    if token: headers['Authorization']='Bearer '+token
    with urlopen(Request(url, data=data, headers=headers, method=method), timeout=5) as r: return r.read()
class OpenHAB:
    def __init__(self,c):
        self.c=c; self.url=c['url'].rstrip('/')+'/rest/items/'; self.token=os.getenv(c.get('token_env','OPENHAB_TOKEN')); self.created=set()
    def ensure(self,name,kind,label,groups=()):
        if name in self.created:return
        try: request(self.url+quote(name),token=self.token)
        except HTTPError as e:
            if e.code!=404 or not self.c.get('auto_create_items',True):raise
            request(self.url+quote(name),'PUT',json.dumps(dict(type=kind,name=name,label=label,groupNames=list(groups))).encode(),self.token)
        self.created.add(name)
    def update(self,name,value):
        request(self.url+quote(name)+'/state','PUT',str(value).encode(),self.token,'text/plain; charset=utf-8')
    def publish(self,mac,d):
        prefix=self.c.get('item_prefix','Acer')+'_'+mac.replace(':','').upper(); group=prefix+'_Group'
        self.ensure(group,'Group',d['name'])
        self.ensure(prefix+'_Online','Switch','Online',[group]); self.update(prefix+'_Online','ON' if d['online'] else 'OFF')
        m=d['latest']
        if not m:return
        for k,v in values(m).items():
            suffix,kind,_,unit=FIELDS[k]; name=prefix+'_'+suffix
            self.ensure(name,kind,suffix,[group]); self.update(name,f'{v} {unit}' if ':' in kind else v)
        b=battery(m['BAT'])
        extra={name+'Status':('String',state) for name,state in sensors(m['SS']).items()}
        if b is not None: extra.update(BatteryPercent=('Number',b[0]),USBConnected=('Switch','ON' if b[1] else 'OFF'))
        if d.get('last_button'): extra['LastButtonPress']=('DateTime',datetime.fromtimestamp(d['last_button'],timezone.utc).isoformat())
        for suffix,(kind,value) in extra.items():
            name=prefix+'_'+suffix; self.ensure(name,kind,suffix,[group]); self.update(name,value)
        name=prefix+'_LastUpdate'; self.ensure(name,'DateTime','Last update',[group]); self.update(name,datetime.fromtimestamp(m['TICK'],timezone.utc).isoformat())
class Webhook:
    def __init__(self,c):self.c=c
    def publish(self,mac,d):request(self.c['url'],'POST',json.dumps(dict(mac=mac,**d)).encode(),os.getenv(self.c.get('token_env','WEBHOOK_TOKEN')))
class MQTT:
    def __init__(self,c):
        import paho.mqtt.client as mqtt
        self.c=c; self.client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2); self.ready=threading.Event()
        self.client.on_connect=lambda client,userdata,flags,reason,properties: self.ready.set() if not reason.is_failure else self.ready.clear()
        self.client.on_disconnect=lambda *args:self.ready.clear()
        if c.get('username'):self.client.username_pw_set(c['username'],os.getenv(c.get('password_env','MQTT_PASSWORD')))
        if c.get('tls'):self.client.tls_set()
        self.client.connect_async(c['host'],c.get('port',1883)); self.client.loop_start()
    def send(self,topic,payload):
        info=self.client.publish(topic,payload,qos=1,retain=True); info.wait_for_publish(timeout=5)
        if not info.is_published():raise RuntimeError('MQTT publish timeout')
    def publish(self,mac,d):
        if not self.ready.is_set():raise RuntimeError('MQTT disconnected')
        ident=mac.replace(':',''); base=self.c.get('topic_prefix','acer')+'/'+ident
        self.send(base+'/availability','online' if d['online'] else 'offline')
        if not d['latest']:return
        self.send(base+'/state',json.dumps(values(d['latest'])))
        if self.c.get('discovery',True):
            for k,(_,_,cls,unit) in FIELDS.items():
                payload=dict(name=k,unique_id='acer_'+ident+'_'+k,state_topic=base+'/state',availability_topic=base+'/availability',value_template='{{ value_json.'+k+' }}',device=dict(identifiers=['acer_'+ident],name=d['name'],manufacturer='Acer'))
                if cls:payload['device_class']=cls
                if unit:payload['unit_of_measurement']=unit
                self.send(self.c.get('discovery_prefix','homeassistant')+'/sensor/acer_'+ident+'/'+k+'/config',json.dumps(payload))
def start_workers(config,devices):
    def worker(connector):
        sent={}
        while True:
            for mac,d in devices.snapshot().items():
                key=(d['latest']['TICK'] if d['latest'] else None,d['online'])
                if sent.get(mac)==key:continue
                try:connector.publish(mac,d); sent[mac]=key
                except Exception:logging.exception('Connector %s failed',type(connector).__name__)
            time.sleep(3)
    for name,cls in [('openhab',OpenHAB),('mqtt',MQTT),('webhook',Webhook)]:
        c=config.get('integrations',{}).get(name,{})
        if c.get('enabled'):threading.Thread(target=worker,args=(cls(c),),daemon=True).start()
