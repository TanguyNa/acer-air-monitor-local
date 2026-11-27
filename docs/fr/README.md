# Acer Air Monitor Local — Redonner vie à un objet connecté abandonné

Version 4.2.0, par [tanguyna](https://github.com/tanguyna). Serveur HTTPS local sur Raspberry Pi, redirection DNS persistante, historique SQLite, dashboard bilingue, batterie en pourcentage et intégration OpenHAB validée sur l’appareil de référence.

Consulter le [sommaire bilingue](../../README.md), puis [l’installation](installation.md), [le matériel](firmware.md), [l’extraction](extraction.md), [la programmation](programming.md), [le journal](reverse-engineering.md), [les intégrations](integrations.md) et [le décodage](decodage.md).

Ne pas publier de firmware, APK, dumps, secrets ou scripts générés. Le patch est réservé au secteur original reconnu par SHA256. La récupération d’urgence, MQTT, Docker et le webhook restent à valider sur matériel. Les COV restent bruts ; les états SS sont déduits du Bluetooth. Réseau local de confiance uniquement. Le projet est indépendant d’Acer.

## Dashboard en fonctionnement

![Dashboard réel v4.2](../images/dashboard-v4.2.png)

Capture réelle de l’installation de référence. Les libellés des états capteurs restent provisoires : le code 2 apparaît pour la température et l’humidité alors que les mesures sont disponibles.
