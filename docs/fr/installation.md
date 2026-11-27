# Installation
Référence : Raspberry Pi 4B, Python 3, réseau local de confiance, IP fixe. Adapter les IP, interfaces et chemins. Le serveur ne requiert pas de compte cloud ; le provisionnement initial d'un appareil réinitialisé n'a pas été testé.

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

Modifier `config.yaml` : conserver initialement 127.0.0.1:8443 pour le test. Définir `ACER_ADMIN_PASSWORD` dans l'environnement sans le publier, lancer `.venv/bin/python main.py --config config.yaml`, puis `curl -k https://127.0.0.1:8443/`. Pour l'Acer, choisir l'IP LAN et le port 443 (privilèges nécessaires). Ne pas exposer sur Internet.

## DNS
Exemple `/etc/dnsmasq-acer.conf` ; vérifier les services déjà à l'écoute sur le port 53 :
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

Tester avec `sudo dnsmasq --test --conf-file=/etc/dnsmasq-acer.conf`, lancer `sudo dnsmasq --no-daemon --conf-file=/etc/dnsmasq-acer.conf`. Vérifier `nslookup airmonitor.byoc.acer.com 192.168.50.10`. Rediriger le DNS via DHCP (alternative non validée intégralement) ou utiliser le patch firmware validé. Ne pas repatcher un appareil fonctionnel.

## systemd
Adapter les [exemples de services](../systemd/) et les copier dans `/etc/systemd/system`. Secrets dans `.env` (chmod 600). `sudo systemctl daemon-reload` puis `sudo systemctl enable --now acer-dns acer-https`. Le service HTTPS de référence tourne en root pour le port 443 ; un compte dédié avec capacité de bind est préférable pour durcir l'installation. Journaux : `sudo journalctl -u acer-https -u acer-dns -f -o cat`. Dashboard `https://SERVEUR/dashboard`, utilisateur admin. Vérifier localement l'empreinte du certificat avant de lui faire confiance.

## Mise à jour et restauration
Extraire à part puis `bash install/upgrade.sh /home/pi/acer-air-monitor-local`. Conserver la sauvegarde indiquée. En cas de problème arrêter HTTPS, renommer le dossier défaillant, recopier la sauvegarde à son emplacement original et redémarrer. DNS et firmware inchangés. Vérifier les nouvelles mesures et OpenHAB.

## Docker (non validé sur matériel)
`docker build -t acer-local .` ; préparer un dossier /data accessible en écriture contenant config et certificats, écoute 0.0.0.0:443. `docker run --rm -p 443:443 --env-file /path/to/private.env -v /path/to/data:/data acer-local`. Adapter l'URL OpenHAB au réseau du conteneur. DNS séparé.
