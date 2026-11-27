# Journal de rétro-ingénierie
Reconstitué à partir des échanges du projet ; photos et logs bruts complets non joints. Adresses propres à l'appareil de référence.

1. Trames BLE décodées avec Bleak ; portée insuffisante et difficultés de compilation/communication du binding OpenHAB.
2. Analyse APK Android : URL cloud et endpoints firmware. FCC HLZAM100 : photos internes, schémas non publics lors des recherches.
3. UART 115200 bauds : identification RTL8195A. FT232RL JTAG instable. FT232H WinUSB et correction de la masse : ID ARM stable 0x4BA00477.
4. CPUID Cortex-M3 0x412FC231 ; SRAM 0x10000000, SDRAM 0x30000000 lisibles. ROM 0x0 et alias apparent 0x08000000. Breakpoint boot 0x44B40 validé. Flash initialement à zéro ou erreurs WAIT.
5. Bit 0 de 0x400002C0 : accès flash 0x98000000 ; en-tête concordant avec UART (Image1 longueur 0x3A88, chargement 0x10000BC8). Petits blocs et redémarrages pour contourner les resets. JEDEC C2 20 15 : Macronix 2 Mio, modèle exact non confirmé.
6. Premier candidat DNS 0x10062A48 : table ARP en réalité. Watchpoint de lecture sur 0x100623C4 ; modification RAM temporaire et redirection DNS vers le Pi. Certificat autosigné accepté en TLS 1.2 par l'Acer de référence.
7. Premier patch RAM abandonné. V2 validé pas à pas sur DNS primaire et secondaire, puis programmation d'un secteur vérifié après essais sur secteur libre. Démarrage à froid concluant. Watchdog et qualité de masse déterminants.
8. Serveur Python : négociation TLS déplacée dans des threads bornés, validation et déduplication, intégrations modulaires, SQLite et dashboard. OpenHAB validé en réel ; MQTT, webhook et Docker restent à valider.

Références à vérifier : FCC HLZAM100 ; miroir SDK Realtek https://git.neulandlabor.de/j3d1/RTL00MP3 ; OpenOCD 0.12.0. Sources non reconsultées indépendamment pour cette publication.
