"""Restricted configuration editor; secrets remain in environment."""
import copy, os, tempfile, threading, yaml
from pathlib import Path
from urllib.parse import urlsplit
from integrations.connectors import request

class Admin:
    def __init__(self,path):
        self.path=Path(path).resolve(); self.lock=threading.Lock()
    def read(self):
        with self.lock: return yaml.safe_load(self.path.read_text())
    def save(self, changes):
        with self.lock:
            c=yaml.safe_load(self.path.read_text())
            for section, allowed in {'devices':{'names','auto_discovery','offline_timeout'},'validation':{'enabled','max_age_seconds','max_history'},'storage':{'enabled','retention_days'},'logging':{'level','log_measurements'},'integrations':{'openhab','mqtt','webhook'}}.items():
                if section not in changes: continue
                v=changes[section]
                if not isinstance(v,dict) or not set(v)<=allowed: raise ValueError('Unsupported settings')
                if section == "integrations":
                    for name, settings in v.items():
                        if not isinstance(settings, dict): raise ValueError("Invalid integration")
                        c.setdefault(section, {}).setdefault(name, {}).update(settings)
                else: c.setdefault(section,{}).update(v)
            for section,key in [('devices','offline_timeout'),('validation','max_history'),('storage','retention_days')]:
                n=c.get(section,{}).get(key,30)
                if type(n) is not int or n<=0: raise ValueError(key)
            if not isinstance(c['devices']['names'],dict) or not all(isinstance(k,str) and isinstance(v,str) for k,v in c['devices']['names'].items()): raise ValueError('names')
            for name in ('openhab','webhook'):
                x=c.get('integrations',{}).get(name,{})
                if x.get('enabled') and urlsplit(x.get('url','')).scheme not in ('http','https'): raise ValueError('Invalid URL')
            fd,tmp=tempfile.mkstemp(dir=self.path.parent)
            try:
                with os.fdopen(fd,'w') as f: yaml.safe_dump(c,f,sort_keys=False); f.flush(); os.fsync(f.fileno())
                st = self.path.stat()
                os.chmod(tmp, st.st_mode & 0o777)
                if os.geteuid() == 0: os.chown(tmp, st.st_uid, st.st_gid)
                os.replace(tmp,self.path)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
    def test(self,name):
        c=self.read()['integrations'][name]
        if not c.get('enabled'): return {'status':'skipped','reason':'disabled'}
        if name in ('webhook','openhab') and not c.get('url'): return {'status':'skipped','reason':'missing_url'}
        if name=='openhab': request(c['url'].rstrip('/')+'/rest/items','GET',token=os.getenv(c.get('token_env','OPENHAB_TOKEN')))
        elif name=='webhook': request(c['url'],'POST',b'{"test":true}',os.getenv(c.get('token_env','WEBHOOK_TOKEN')))
        elif name=='mqtt':
            from integrations.connectors import MQTT
            m=MQTT(c)
            try:
                if not m.ready.wait(8): raise RuntimeError('MQTT connection timeout')
            finally: m.client.disconnect(); m.client.loop_stop()
        else: raise ValueError('Unknown integration')
