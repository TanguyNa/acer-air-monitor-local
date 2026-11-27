import argparse, logging, ssl, os
from pathlib import Path
from core.storage import Storage
from core.admin import Admin
from integrations.connectors import start_workers
from core.config import load_config
from core.devices import Devices
from core.server import AcerHTTPSServer, AcerHandler

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', default='config.yaml')
    args = parser.parse_args()
    c = load_config(args.config)
    logging.basicConfig(level=c['logging']['level'], format='%(asctime)s %(levelname)s %(message)s')
    s = c['server']
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = context.maximum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(s['tls']['certificate'], s['tls']['private_key'])
    devices = Devices(c)
    if c.get("storage", {}).get("enabled", True):
        devices.storage = Storage(str(Path(args.config).resolve().parent / c.get("storage", {}).get("path", "measurements.sqlite3")), c.get("storage", {}).get("retention_days",30))
    if c.get("dashboard", {}).get("enabled") and not os.getenv("ACER_ADMIN_PASSWORD"):
        logging.warning("Dashboard disabled: set ACER_ADMIN_PASSWORD")
    start_workers(c, devices)
    with AcerHTTPSServer((s['host'],s['port']), AcerHandler, context, c, devices) as server:
        server.admin_config = Admin(args.config)
        logging.info('Acer Air Monitor Local v4.2 listening on %s:%s', s['host'],s['port'])
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == '__main__':
    main()
