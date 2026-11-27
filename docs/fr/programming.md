# Programmation et restauration

Risque de rendre l’appareil inutilisable. Sauvegarder deux lectures indépendantes des 2 Mio et comparer les SHA256. Ne pas utiliser sur un autre firmware. Vérifier la masse, la batterie, le CPUID et la configuration SPI. Générer les scripts dans un dossier privé neuf, en adaptant le DNS. Ne jamais publier ce dossier. La commande suivante suppose que le matériel est déjà connecté et validé selon firmware.md.

```bash
python firmware/generate_scripts.py original.bin private-generated --dns 192.168.50.10
```

```bash
cd private-generated
openocd -c 'adapter driver ftdi' -c 'ftdi vid_pid 0x0403 0x6014' \
 -c 'ftdi channel 0' -c 'ftdi layout_init 0x0008 0x000b' \
 -c 'transport select jtag' -c 'adapter speed 100' -c 'reset_config none' \
 -c 'jtag newtap rtl8195a cpu -irlen 4 -expected-id 0x4ba00477' \
 -c 'dap create rtl8195a.dap -chain-position rtl8195a.cpu' \
 -c 'target create rtl8195a.cpu cortex_m -dap rtl8195a.dap' \
 -c init -f acer_install_dns_patch.tcl
```

Le script compare le secteur entier avant effacement, désactive le watchdog, vérifie chaque page et sauvegarde la relecture. Comparer `acer_dns_patch_readback.bin` à `patched.bin` avec `sha256sum`. En cas d’erreur ne pas redémarrer ni reprendre l’exécution. Pour restaurer un patch intact, remplacer le nom du script par `acer_restore_original_firmware.tcl` et comparer la relecture à `original.bin`. La récupération d’urgence (`acer_emergency_recovery.tcl`) accepte un secteur partiellement écrit : procédure expérimentale, non validée sur matériel, à réserver à un opérateur expérimenté. Les modèles dérivent des scripts originaux ; leur génération a été vérifiée hors ligne, pas leur exécution sur un autre appareil.
