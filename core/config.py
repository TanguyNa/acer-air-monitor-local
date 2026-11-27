from pathlib import Path
import yaml

def load_config(path):
    path = Path(path).resolve()
    c = yaml.safe_load(path.read_text(encoding='utf-8'))
    s = c['server']
    for key in ('certificate', 'private_key'):
        s['tls'][key] = str(path.parent / s['tls'][key])
    for key in ('port', 'max_clients', 'max_body_size', 'http_timeout'):
        if type(s[key]) is not int or s[key] <= 0:
            raise ValueError(f'Invalid server.{key}')
    if s['port'] > 65535 or s['tls']['handshake_timeout'] <= 0:
        raise ValueError('Invalid port or TLS timeout')
    if c['validation']['max_history'] <= 0 or c['validation']['max_age_seconds'] < 0 or c['devices']['offline_timeout'] <= 0:
        raise ValueError('Invalid history or timeout')
    return c
