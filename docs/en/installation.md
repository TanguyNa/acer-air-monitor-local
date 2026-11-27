# Installation
Reference: Raspberry Pi 4B, Python 3, trusted LAN, fixed server IP. Replace example IPs, interface and paths with your own. No cloud account is required by this receiver; initial device provisioning from scratch was not tested.

```bash
sudo apt install python3 python3-venv openssl dnsmasq
cd acer-air-monitor-local
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp config.example.yaml config.yaml
mkdir -p certs
openssl req -x509 -nodes -days 3650 -newkey rsa:2048 -keyout certs/acer.key -out certs/acer.crt -subj '/CN=airmonitor.byoc.acer.com' -addext 'subjectAltName=DNS:airmonitor.byoc.acer.com'
chmod 600 certs/acer.key
.venv/bin/python -m unittest discover -s tests -v
```

Edit `config.yaml`: initially keep loopback port 8443 for a local test. Set `ACER_ADMIN_PASSWORD` in the environment (do not commit it), run `.venv/bin/python main.py --config config.yaml`, then `curl -k https://127.0.0.1:8443/`. For real sensor traffic set host to your LAN IP and port 443. Privileged port requires appropriate OS privileges. Keep the service off the Internet.

## DNS
Example `/etc/dnsmasq-acer.conf` (check for existing port 53 listeners first; do not disrupt your network DNS):
```ini
port=53
interface=eth0
listen-address=192.168.50.10
bind-interfaces
no-resolv
no-hosts
server=192.168.50.1
address=/airmonitor.byoc.acer.com/192.168.50.10
address=/iotws.acer.com/192.168.50.10
address=/api.cloud.acer.com/192.168.50.10
address=/ws.gtm.acer.com/192.168.50.10
log-queries
log-facility=-
```

Run `sudo dnsmasq --test --conf-file=/etc/dnsmasq-acer.conf` then `sudo dnsmasq --no-daemon --conf-file=/etc/dnsmasq-acer.conf`. Check `nslookup airmonitor.byoc.acer.com 192.168.50.10`. Either arrange network DHCP DNS to use this server (alternative not fully tested), or use the validated firmware method described separately. Do not patch an already working device.

## systemd
See [service examples](../systemd/). Adapt paths and IPs. Store secrets in a chmod 600 `.env` file. Install units under `/etc/systemd/system`, then `sudo systemctl daemon-reload` and `sudo systemctl enable --now acer-dns acer-https`. The reference HTTPS service runs as root for port 443; hardening or a dedicated service user with bind capability is recommended before broader deployment. Check `sudo journalctl -u acer-https -u acer-dns -f -o cat`. Dashboard: `https://SERVER/dashboard`, user admin. Trust the certificate only after checking its fingerprint locally.

## Upgrade and rollback
Stage the release separately; run `bash install/upgrade.sh /home/pi/acer-air-monitor-local` for an existing installation. Keep the printed backup. If needed stop HTTPS, rename the failed directory, copy the backup back to its original path and restart. DNS and firmware are not changed. Confirm actual new measurements and OpenHAB updates.

## Docker (not hardware validated)
`docker build -t acer-local .`; prepare writable `/data` with config and certs, host 0.0.0.0, port 443. Run `docker run --rm -p 443:443 --env-file /path/to/private.env -v /path/to/data:/data acer-local`. Adapt OpenHAB URL to container networking. DNS remains separate.
