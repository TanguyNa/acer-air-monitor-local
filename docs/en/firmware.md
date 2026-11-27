# Hardware and firmware notes
Only the reference AM100 running 1.01.3000.2000 was validated. Never assume another unit has identical layout. Disconnect power before soldering; use 3.3 V logic, common ground, no adapter power connection. Reconnect the Wi-Fi antenna before powering up.

| FT232H | Target |
|---|---|
| AD0 | JTAG_CLK |
| AD1 | JTAG_TDI |
| AD2 | JTAG_TDO |
| AD3 | JTAG_TMS |
| GND | GND |

TRST disconnected. Windows: Zadig WinUSB for Single RS232-HS (0403:6014); OpenOCD 0.12.0. Read-only connection test:
```bash
openocd -c 'adapter driver ftdi' -c 'ftdi vid_pid 0x0403 0x6014' -c 'ftdi channel 0' -c 'ftdi layout_init 0x0008 0x000b' -c 'transport select jtag' -c 'adapter speed 100' -c 'reset_config none' -c 'jtag newtap rtl8195a cpu -irlen 4 -expected-id 0x4ba00477' -c 'dap create rtl8195a.dap -chain-position rtl8195a.cpu' -c 'target create rtl8195a.cpu cortex_m -dap rtl8195a.dap' -c init -c halt -c 'mdw 0xE000ED00 1' -c resume -c shutdown
```
Expected CPUID 0x412fc231. Stop if ID or voltage differs. Flash access requires temporary SPI pin enable at 0x400002C0 bit 0; preserve original register. Reads were performed in 32/64 KiB chunks, with recovery from watchdog resets. Full range 0x98000000–0x981FFFFF. Do not treat a successful read as proof of integrity; repeat and compare.

## Patch design
DNS setter RAM 0x10016F5C, flash offset 0x90F6C, sector 0x90000. Original bytes `02 28 0a da df f8 68 24 93 68 00 2b 18 bf 00 29 03 d0 0b 68 0b b1 42 f8 20 30 70 47`. The generated V2 patch encodes the chosen IPv4 address. Bounds check, load table pointer, check initialized state, ignore secondary index and null pointer, load IPv4 constant using MOVW/MOVT, store primary, return. Does not actively clear a previously set secondary DNS. DHCP IP and gateway unchanged.

Original sector SHA256 `df8d33ef5afc365ea3e1fb7f748afb27dd12da449e732fac33c1a021a54586b6`.

`python firmware/patch_dns.py original.bin patched.bin --dns 192.168.50.10` accepts original 4096-byte sector or 2 MiB image; never writes hardware. Keep dumps private.

See [programming and recovery](programming.md).


![FT232H wiring](../images/ft232h-wiring.jpg)

![FT232H chip](../images/ft232h-chip.jpg)

## Reference hardware photographs

![Both PCB faces](../images/am100-pcb-redacted.png)

![Actual JTAG connection](../images/am100-ft232h-connection.jpg)

Original photographs with opaque masks over identifying labels. Follow the verified signal table above, not wire colors. The adapter does not supply power to the AM100.
