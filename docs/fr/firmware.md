# Matériel et firmware
Seul l'AM100 de référence en 1.01.3000.2000 a été validé. Ne pas supposer que les autres appareils ont les mêmes adresses. Couper l'alimentation avant soudure, logique 3,3 V, masse commune, aucune alimentation par l'adaptateur. Rebrancher l'antenne Wi-Fi avant mise sous tension.

| FT232H | Cible |
|---|---|
| AD0 | JTAG_CLK |
| AD1 | JTAG_TDI |
| AD2 | JTAG_TDO |
| AD3 | JTAG_TMS |
| GND | GND |

TRST non connecté. Windows : Zadig WinUSB Single RS232-HS (0403:6014), OpenOCD 0.12.0. Commande de connexion :
```bash
openocd -c 'adapter driver ftdi' -c 'ftdi vid_pid 0x0403 0x6014' -c 'ftdi channel 0' -c 'ftdi layout_init 0x0008 0x000b' -c 'transport select jtag' -c 'adapter speed 100' -c 'reset_config none' -c 'jtag newtap rtl8195a cpu -irlen 4 -expected-id 0x4ba00477' -c 'dap create rtl8195a.dap -chain-position rtl8195a.cpu' -c 'target create rtl8195a.cpu cortex_m -dap rtl8195a.dap' -c init -c halt -c 'mdw 0xE000ED00 1' -c resume -c shutdown
```
 CPUID attendu 0x412fc231. Arrêter si ID ou tension diffèrent. Accès flash : activation temporaire du bit 0 de 0x400002C0, sauvegarde/restauration du registre. Lectures par blocs 32/64 Kio, resets watchdog rencontrés. Plage 0x98000000–0x981FFFFF. Répéter et comparer les lectures.

## Patch
Fonction DNS RAM 0x10016F5C, offset flash 0x90F6C, secteur 0x90000. SHA256 du secteur original : `df8d33ef5afc365ea3e1fb7f748afb27dd12da449e732fac33c1a021a54586b6`. Le générateur encode l’adresse DNS choisie. V2 : contrôle index, chargement pointeur table, vérification initialisation, ignore index secondaire et pointeur nul, charge IPv4 via MOVW/MOVT, écrit DNS primaire et retourne. Ne vide pas activement un DNS secondaire déjà présent. IP DHCP et passerelle inchangées.

`python firmware/patch_dns.py original.bin patched.bin --dns 192.168.50.10` accepte le secteur original de 4096 octets ou l'image 2 Mio, ne programme jamais le matériel. Garder les dumps privés.

Voir [programmation et restauration](programming.md).


![FT232H wiring](../images/ft232h-wiring.jpg)

![FT232H chip](../images/ft232h-chip.jpg)

## Photos du matériel de référence

![Deux faces du circuit imprimé](../images/am100-pcb-redacted.png)

![Montage JTAG réel](../images/am100-ft232h-connection.jpg)

Photos originales avec masquage opaque des étiquettes d’identification. Suivre le tableau des signaux validés ci-dessus, et non les couleurs des fils. L’adaptateur ne fournit pas l’alimentation de l’AM100.
