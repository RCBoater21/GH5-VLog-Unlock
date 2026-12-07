# Physical reproduction record

This document separates the original developer's report from a second, independent camera test. Personal serial numbers and raw ROM/activation records are deliberately excluded.

## Original GH5 v2.7 research — @dm4uz3

- Device: Panasonic DC-GH5 firmware **2.7**.
- Service enumeration: `04DA:2370` with vendor interface `ff/a0/b0`.
- Used the service-client `0x9C` halfword write to set `0x05F0F2CC = 1`, then `0x04030000 = 1`.
- Waited approximately 30 seconds and powered off normally.
- Reported V-Log L remained available after reboot and battery removal.
- Mapped memory and studied the official `ACTIVE.LST` import flow; the actual nonvolatile backing mechanism remains unproven.

## Independent Windows reproduction — December 2026

- Device: **another** Panasonic DC-GH5, successfully identified as firmware **2.7** using a read-only probe.
- Windows service mode initially enumerated as normal `04DA:2382`; after correcting the service/USB connection, it enumerated as `04DA:2370`.
- WinUSB driver bound to the service device. Original researcher-provided `lumix_service.py` worked with Python 3.14, PyUSB/libusb backend.
- Initial `Access denied (insufficient permissions)` occurred while another GH5 utility still held the interface. Closing it resolved the conflict.
- Physical read command `--read 0x0402C000` returned 1,024 bytes and contained `Panasonic` and `DC-GH5`.
- Ran both exact 16-bit write commands in their documented order. The camera showed V-Log L.
- After normal power-off, **battery removal**, and an attempted power discharge, V-Log L **remained enabled**.

**Evidence scope:** the second user explicitly reported success and persistence. The assistant did not independently inspect a recorded V-Log file, capture post-write hexdumps, or reverse-engineer the backing store. The Windows GUI was independently validated for read-only USB communication, not for hardware writing; the **Python client** performed the successful write sequence.

## Safe ways to contribute more data

Contributors can share model string, firmware version, USB VID/PID, whether detection and read-only probes succeeded, and observed post-restart behavior. **Never publish personal serial numbers, board IDs, `SERIAL.LST`, `ACTIVE.LST`, EEPROM/ROM backups, or memory dumps containing unique identifiers.**
