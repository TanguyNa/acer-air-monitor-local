# Acer Air Monitor Local — Bringing an abandoned IoT device back to life

An open-source local cloud replacement and a complete reverse-engineering journey for the Acer Air Monitor AM100.

**v4.2.0** · [tanguyna](https://github.com/tanguyna) · MIT · [Français](docs/fr/README.md)

The reference AM100 (firmware 1.01.3000.2000) sends measurements to a local Python HTTPS receiver on a Raspberry Pi 4B. DNS redirection survives cold boot. The dashboard provides live readings, SQLite history, color-coded indicators, battery percentage and USB status, sensor diagnostics and OpenHAB integration. The reference installation and OpenHAB were validated by the owner. No vendor firmware, APK, credentials or raw memory dumps are distributed.

## Dashboard

![Live dashboard on the reference AM100](docs/images/dashboard-v4.2.png)

Actual v4.2 screenshot from the reference installation. The sensor-state labels are provisional; the screenshot shows code 2 for temperature and humidity while readings remain available.

## Start here

| English | Français |
|---|---|
| [Installation](docs/en/installation.md) | [Installation](docs/fr/installation.md) |
| [Hardware and wiring](docs/en/firmware.md) | [Matériel et câblage](docs/fr/firmware.md) |
| [Flash extraction](docs/en/extraction.md) | [Extraction flash](docs/fr/extraction.md) |
| [Programming and recovery](docs/en/programming.md) | [Programmation et restauration](docs/fr/programming.md) |
| [Reverse-engineering diary](docs/en/reverse-engineering.md) | [Journal de rétro-ingénierie](docs/fr/reverse-engineering.md) |
| [Integrations and protocol](docs/en/integrations.md) | [Intégrations et protocole](docs/fr/integrations.md) |
| [Decoding](docs/en/decoding.md) | [Décodage](docs/fr/decodage.md) |

## Architecture

```mermaid
flowchart LR
 A[AM100] -->|DNS| D[Local dnsmasq]
 A -->|HTTPS TLS 1.2| P[Python receiver]
 P --> S[SQLite]
 P --> O[OpenHAB]
 P --> M[MQTT / webhook]
 S --> W[Dashboard]
```

## Safety and scope

Try network DNS redirection before modifying firmware. Flash programming can brick a device. Only the exact supported sector hash is accepted by the offline generator. Emergency recovery, factory-reset provisioning, Docker, MQTT and webhook are not validated on hardware. VOC units and HTTPS sensor-state mapping remain uncertain. Last button press is held in memory until restart. Keep services on a trusted LAN; sensor ingestion is unauthenticated. See [SECURITY.md](SECURITY.md).

Run `python -m unittest discover -s tests -v` after installing requirements. Existing installations can use `bash install/upgrade.sh /path/to/acer-air-monitor-local` from a separate staging directory. No firmware or DNS changes are made by the upgrade script.

Independent community project, not affiliated with Acer. MIT covers project code and original documentation, not vendor software or third-party dependencies.
