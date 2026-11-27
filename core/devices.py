import json, logging, re, threading, time
from collections import OrderedDict, Counter
from .validation import validate

class Devices:
    def __init__(self, config):
        self.config = config
        self.storage = None
        self.lock = threading.Lock()
        self.history = OrderedDict()
        self.devices = {}
        self.names = {k.lower(): v for k,v in config['devices']['names'].items()}

    def process(self, mac, data):
        mac = mac.lower()
        if not re.fullmatch(r'(?:[0-9a-f]{2}:){5}[0-9a-f]{2}', mac):
            return 'invalid_mac'
        if not self.config['devices']['auto_discovery'] and mac not in self.names:
            return 'unknown_device'
        now = time.time()
        v = self.config['validation']
        errors = validate(data, v['enabled'])
        with self.lock:
            d = self.devices.setdefault(mac, {'name': self.names.get(mac, mac), 'counts': Counter(), 'latest': None, 'last_seen': None})
            d['last_seen'] = now
            if errors:
                status = 'invalid'
            else:
                key = (mac, data['TICK'], json.dumps(data, sort_keys=True))
                if key in self.history:
                    self.history.move_to_end(key)
                    status = 'duplicate'
                else:
                    self.history[key] = True
                    while len(self.history) > v['max_history']:
                        self.history.popitem(last=False)
                    if now-data['TICK'] > v['max_age_seconds']:
                        status = 'historical'
                    elif d['latest'] is not None and data['TICK'] <= d['latest']['TICK']:
                        status = 'out_of_order'
                    else:
                        d['latest'] = dict(data)
                        if data.get('BUT') == 'y': d['last_button'] = data['TICK']
                        status = 'live'
            d['counts'][status] += 1
            counts = dict(d['counts'])
        if self.storage and status in ('live','historical','out_of_order'):
            try: self.storage.add(mac,data)
            except Exception: logging.exception('Storage failure')
        logging.info('%s %s counts=%s', mac, status, counts)
        if errors:
            logging.warning('%s: %s', mac, '; '.join(errors))
        elif self.config['logging']['log_measurements'] and status == 'live':
            logging.info('Measurement %s temperature=%.2f C data=%s', mac, data['TEMP']/100, json.dumps(data))
        return status

    def snapshot(self):
        with self.lock:
            return {mac: {**d, 'counts': dict(d['counts']), 'online': time.time()-d['last_seen'] <= self.config['devices']['offline_timeout']} for mac,d in self.devices.items()}
