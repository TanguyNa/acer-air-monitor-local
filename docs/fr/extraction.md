# Extraction de la flash
Utiliser la commande de connexion du [guide matériel](firmware.md), en remplaçant les options finales halt/read/resume/shutdown par celles ci-dessous. Commencer par un bloc de 32 Kio ; répéter avec des noms et adresses distincts, vérifier chaque résultat. En cas de perte JTAG, arrêter et contrôler le matériel. Un reset pendant une lecture invalide le bloc. Ne pas programmer avant d'avoir deux lectures complètes indépendantes identiques.

```bash
-c halt \
-c 'set original [lindex [read_memory 0x400002C0 32 1] 0]' \
-c 'mww 0x400002C0 [expr {$original | 1}]' \
-c 'sleep 10' \
-c 'set status [catch {dump_image block_000000.bin 0x98000000 0x8000} result]' \
-c 'echo "DUMP STATUS: $status $result"' \
-c 'mww 0x400002C0 $original' \
-c 'mdw 0xE000ED00 1' \
-c resume -c shutdown
```

Lire 64 blocs de 0x8000 octets de 0x98000000 à 0x981F8000. Nommer selon l’offset hexadécimal sur six chiffres ; concaténer dans l’ordre lexical. Taille attendue 2097152 octets. Garder les fichiers privés. Procédure reconstituée, non retestée sur matériel.

```bash
cat block_??????.bin > original.bin
wc -c original.bin
sha256sum original.bin
```
