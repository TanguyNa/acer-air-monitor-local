# Flash extraction
Use the connection command in [hardware](firmware.md), replacing the final halt/read/resume/shutdown options with the following options. Start with one 32 KiB block; repeat with distinct names and addresses, checking every result. If the debug connection fails, stop and inspect the hardware state. A reset during a read invalidates that block. Do not program until two independent complete reads agree.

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

Read 64 blocks of 0x8000 bytes from 0x98000000 through 0x981F8000. Name by six-digit hexadecimal offset; concatenate in lexical order. Expected size 2097152 bytes. Keep files private. This is a reconstructed procedure, not a newly hardware-tested extraction script.

```bash
cat block_??????.bin > original.bin
wc -c original.bin
sha256sum original.bin
```
