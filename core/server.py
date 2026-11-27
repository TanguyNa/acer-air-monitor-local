import ssl, socket, threading, logging, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
import os, hmac, base64, time, csv, io
from pathlib import Path

def log(message):
    logging.info(message)

class AcerHandler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        logging.info('HTTP %s %s', self.client_address[0], fmt % args)

    def reply(self):
        body = b'{"status":"success"}'
        self.close_connection = True
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(body)

    def admin(self):
        password=os.getenv('ACER_ADMIN_PASSWORD')
        if not self.server.config.get('dashboard',{}).get('enabled') or not password:
            self.send_error(404); return False
        expected='Basic '+base64.b64encode(('admin:'+password).encode()).decode()
        if not hmac.compare_digest(self.headers.get('Authorization','').encode(),expected.encode()):
            self.send_response(401); self.send_header('WWW-Authenticate','Basic realm="Acer Local"'); self.send_header('Content-Length','0'); self.end_headers(); return False
        return True

    def output(self,body,kind):
        self.close_connection=True
        self.send_response(200); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Connection','close'); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        u=urlsplit(self.path); path=u.path.rstrip('/') or '/'
        if path=='/dashboard' or path.startswith('/api/'):
            if not self.admin(): return
            if path=='/dashboard':
                self.output((Path(__file__).parent/'dashboard.html').read_bytes(),'text/html; charset=utf-8'); return
            if path=='/api/settings':
                settings=self.server.admin_config.read()
                for connector in settings.get('integrations',{}).values():
                    for key in ('password','token','secret','api_key'): connector.pop(key,None)
                self.output(json.dumps(settings).encode(),'application/json'); return
            if path=='/api/devices':
                self.output(json.dumps(self.server.devices.snapshot()).encode(),'application/json'); return
            if path in ('/api/history','/api/export'):
                q=parse_qs(u.query)
                try:
                    mac=q['mac'][0]; start=int(q.get('start',[time.time()-86400])[0]); end=int(q.get('end',[time.time()])[0])
                    if start>end: raise ValueError()
                except (KeyError,ValueError): self.send_error(400); return
                rows=self.server.devices.storage.query(mac,start,end) if self.server.devices.storage else []
                if path=='/api/history': self.output(json.dumps(rows).encode(),'application/json'); return
                f=io.StringIO(); w=csv.writer(f); keys=['TICK','TEMP','HUM','CO2','VOC','IAQ','PM25','PM10','LUX','BAT','SS']; w.writerow(keys); w.writerows([[r.get(k) for k in keys] for r in rows]); self.output(f.getvalue().encode(),'text/csv'); return
            self.send_error(404); return
        self.reply()

    def do_POST(self):
        self.close_connection = True
        path=urlsplit(self.path).path.rstrip('/')
        if path.startswith('/api/'):
            if not self.admin(): return
            if self.headers.get('X-Acer-Admin') != '1' or self.headers.get('Content-Type','').split(';')[0] != 'application/json':
                self.send_error(403); return
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=65536: raise ValueError('Invalid body length')
                data=json.loads(self.rfile.read(n))
                result = {'status':'success'}
                if path=='/api/settings': self.server.admin_config.save(data)
                elif path=='/api/test': result = self.server.admin_config.test(data['integration']) or result
                else: self.send_error(404); return
                self.output(json.dumps(result).encode(),'application/json')
            except Exception:
                logging.exception('Admin request failed'); self.send_error(400,'Configuration or connection test failed')
            return
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length < 0 or length > self.server.config['server']['max_body_size']:
                self.send_error(413)
                return
            raw = self.rfile.read(length)
            if len(raw) != length:
                self.send_error(400)
                return
            params = parse_qs(raw.decode('utf-8'))
            if 'value' in params:
                measures = json.loads(params['value'][0])
                if not isinstance(measures, list):
                    self.send_error(400)
                    return
                for data in measures:
                    self.server.devices.process(params.get('mac', [''])[0], data)
            self.reply()
        except (ValueError, UnicodeError):
            self.send_error(400)
        except (socket.timeout, TimeoutError):
            logging.warning('HTTP read timeout')

class AcerHTTPSServer(ThreadingHTTPServer):

    request_queue_size = 64
    daemon_threads = True
    allow_reuse_address = True
    block_on_close = False

    def __init__(self, address, handler, context, config, devices):
        self.config = config
        self.devices = devices

        self.ssl_context = context

        self.client_slots = threading.BoundedSemaphore(
            config["server"]["max_clients"]
        )

        super().__init__(address, handler)

    def process_request(self, request, client_address):

        if not self.client_slots.acquire(blocking=False):

            log(
                f"[TCP] Trop de clients : "
                f"{client_address[0]}"
            )

            self.shutdown_request(request)
            return

        try:

            super().process_request(
                request,
                client_address
            )

        except Exception:

            self.client_slots.release()
            self.shutdown_request(request)

            raise

    def process_request_thread(
        self, request, client_address
    ):

        tls_socket = None

        try:

            request.settimeout(self.config["server"]["tls"]["handshake_timeout"])

            # Negociation TLS dans le thread client,
            # et non dans la boucle principale.

            tls_socket = self.ssl_context.wrap_socket(
                request,
                server_side=True,
                do_handshake_on_connect=False
            )

            tls_socket.do_handshake()

            log(
                f"[TLS OK] {client_address[0]} "
                f"{tls_socket.version()}"
            )

            tls_socket.settimeout(self.config["server"]["http_timeout"])

            self.finish_request(
                tls_socket,
                client_address
            )

        except (socket.timeout, TimeoutError):

            log(
                f"[TIMEOUT] {client_address[0]}"
            )

        except ssl.SSLError as error:

            log(
                f"[TLS ERREUR] "
                f"{client_address[0]} : {error}"
            )

        except (ConnectionResetError, BrokenPipeError):

            log(
                f"[TCP] Connexion interrompue : "
                f"{client_address[0]}"
            )

        except Exception as error:

            log(
                f"[ERREUR CLIENT] "
                f"{client_address[0]} : {error}"
            )

        finally:

            try:

                if tls_socket is not None:

                    self.shutdown_request(tls_socket)

                else:

                    self.shutdown_request(request)

            finally:

                self.client_slots.release()


