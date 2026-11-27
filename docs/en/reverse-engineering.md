# Reverse-engineering diary
Reconstructed from the project conversation; original photographs and complete raw logs are not bundled. Addresses refer to the reference unit only.

1. BLE advertisements were decoded with Bleak; limited range through walls and OpenHAB binding build/communication issues made this unsuitable.
2. Android APK inspection revealed Acer cloud URLs and firmware endpoints. FCC ID HLZAM100 provided internal photographs; schematics were not publicly available in the investigation.
3. UART at 115200 baud identified RTL8195A and boot messages. FT232RL JTAG attempts yielded unreliable IDs. FT232H with WinUSB and a corrected ground gave stable ARM ID 0x4BA00477.
4. Cortex-M3 CPUID 0x412FC231; SRAM at 0x10000000 and SDRAM at 0x30000000 were readable. ROM at 0x0 and apparent alias 0x08000000. Boot breakpoint 0x44B40 worked. Flash initially returned zero or WAIT errors.
5. Enabling bit 0 of 0x400002C0 made flash at 0x98000000 readable; header matched UART Image1 length 0x3A88 and load 0x10000BC8. Small blocks and power cycles overcame resets. JEDEC C2 20 15 indicated Macronix 2 MiB. Exact chip model unconfirmed.
6. An initial DNS candidate was actually an ARP table (0x10062A48). A read watchpoint established use of 0x100623C4; temporary RAM change redirected DNS to the Pi. TLS 1.2 with a self-signed certificate was accepted by the reference sensor.
7. A first RAM code patch was abandoned. V2 replaced the DNS setter, tested primary and secondary calls by stepping, then programmed a verified sector after tests on an erased spare sector. Cold boot confirmed persistent DNS. Watchdog and ground connection were important.
8. Python receiver evolved from a blocking TLS listener to bounded worker threads, validation and deduplication, then modular integrations and SQLite dashboard. OpenHAB was validated on real hardware. MQTT, webhook and Docker remain unvalidated on hardware.

References for further verification: FCC ID HLZAM100; Realtek SDK mirror https://git.neulandlabor.de/j3d1/RTL00MP3 ; OpenOCD 0.12.0. These references have not been independently re-fetched for this release.
