# Programming and recovery

Risk of bricking the device. Save two independent 2 MiB reads and compare SHA256 hashes. Do not use on other firmware. Check ground, battery, CPUID and SPI configuration. Generate scripts in a new private directory, adapting DNS. Never publish that directory. The command assumes hardware has already been connected and checked as described in firmware.md.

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

The script checks the entire sector before erasing, disables the watchdog, verifies each page and saves readback. Compare `acer_dns_patch_readback.bin` with `patched.bin` using `sha256sum`. On failure do not reset or resume. To restore an intact patch, substitute `acer_restore_original_firmware.tcl` and compare readback with `original.bin`. Emergency recovery (`acer_emergency_recovery.tcl`) accepts a partially written sector: experimental, not hardware-tested, for experienced operators only. Templates derive from original scripts; generation was verified offline, not execution on another device.
