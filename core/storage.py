import sqlite3, json, time, threading
class Storage:
    def __init__(self,path,days=30):
        self.db=sqlite3.connect(path,check_same_thread=False); self.lock=threading.Lock(); self.days=days
        with self.db:
            self.db.execute('PRAGMA journal_mode=WAL')
            self.db.execute('CREATE TABLE IF NOT EXISTS samples(mac TEXT,tick INTEGER,data TEXT,PRIMARY KEY(mac,tick))')
        self.last_cleanup=0
    def add(self,mac,data):
        with self.lock,self.db:
            self.db.execute('INSERT OR IGNORE INTO samples VALUES(?,?,?)',(mac,data['TICK'],json.dumps(data,allow_nan=False)))
            if time.time()-self.last_cleanup>3600:
                self.db.execute('DELETE FROM samples WHERE tick<?',(time.time()-self.days*86400,)); self.last_cleanup=time.time()
    def query(self,mac,start,end):
        with self.lock:
            return [json.loads(r[0]) for r in self.db.execute('SELECT data FROM samples WHERE mac=? AND tick BETWEEN ? AND ? ORDER BY tick LIMIT 100000',(mac,start,end))]
