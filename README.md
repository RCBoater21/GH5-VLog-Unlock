# Panasonic GH5 V-Log L service-mode reproduction

**A reproducible, command-line record of the GH5 firmware 2.7 V-Log L activation research.**

> **Status (December 2026): two physical DC-GH5 bodies running firmware 2.7 have independently exhibited V-Log L activation that persisted after battery removal.** The original method and USB client were developed by **@dm4uz3**. A second owner reproduced it on Windows with the *unmodified original Python script*. This is a community research project, **not** official Panasonic software.

**Scope:** Panasonic **DC-GH5**, firmware **2.7 only** (`0x0270`). The reported method has not been established for GH5 2.8/2.6, GH5S, GH5 II or other cameras.

## What you'll need

- A DC-GH5 running firmware **2.7**, a charged battery, and an SD card in slot 1.
- A data-capable USB cable, Windows 10/11 or Linux PC, Python 3, PyUSB and a libusb 1.0 backend.
- A careful read of [warnings and unknowns](#important-warning) before changing camera memory.

| Platform | Complete directions |
| --- | --- |
| **Windows 10 / 11** | [Windows setup, WinUSB, read-only preflight, two writes](docs/WINDOWS.md) |
| **Linux** | [Linux dependencies, udev, service mode and two writes](docs/LINUX.md) |
| Troubleshooting | [Normal USB PID, missing driver, access denied, no backend](docs/TROUBLESHOOTING.md) |
| Research | [USB protocol, addresses and what persistence does *not* prove](docs/TECHNICAL.md) |
| Verification | [Two independent GH5 2.7 reproduction reports](docs/REPRODUCTION_REPORT.md) |

## Quick technical overview

1. **Enter service mode**: camera OFF, mode dial **P**, drive dial **Single**. Hold **Playback + AF/AE LOCK** while switching power ON. The hidden `ROM BACKUP` menu may appear.
2. **Connect USB** and verify service VID:PID **`04DA:2370`**. `04DA:2382` is the normal USB connection and is **not** the interface used by this method.
3. **Prepare the Python client** and check read-only access before any write.
4. **Use the camera's DSC→SD backup option** if available, save backups elsewhere, and keep away from the restore functions.
5. **Only for unactivated firmware 2.7**, issue the two precise halfword writes using the contributor script, wait about 30 seconds, shut down normally, and check V-Log L after reboot.

Read the full platform-specific guide rather than relying only on this overview.

## Read-only preflight (recommended)

After [setting up the USB driver and Python dependencies](docs/WINDOWS.md), test the actual camera:

```powershell
py .\tools\lumix_service.py --read 0x0402C000
py .\tools\preflight.py
```

The first command reads a 1 KiB block that should contain `Panasonic` and `DC-GH5`. The second checks the model, firmware halfword (`0x0270`), and both original activation flags. Neither script writes during these checks. **Stop if anything unexpected is reported.**

## Experimental activation (real hardware writes)

The original @dm4uz3 client sends the exact frames that worked on the two researched GH5 bodies. **Run the commands separately, after read-only verification and backups**, and never continue after an error:

**Windows PowerShell:**

```powershell
py .\tools\lumix_service.py --write 0x05F0F2CC 0x0001
py .\tools\lumix_service.py --write 0x04030000 0x0001
Start-Sleep -Seconds 30
```

**Linux shell:**

```bash
python3 tools/lumix_service.py --write 0x05F0F2CC 0x0001
python3 tools/lumix_service.py --write 0x04030000 0x0001
sleep 30
```

Then power OFF **normally** with the switch, restart, and check **Photo Style → V-Log L**. If available, test a real clip and, optionally, persistence after another normal shutdown and battery removal. **Do not battery-pull as the first shutdown. Do not rerun the writes if already activated.**

## Important warning

**This modifies real camera memory and bypasses the normal DMW-SFU1 activation flow.** It may void warranties, conflict with licensing terms or local rules, and could leave the body unstable or corrupted. No reliable reversal or universal recovery procedure is known. A `DSC→SD` ROM backup is a precaution, **not** a guaranteed restoration mechanism. Only tested observations for GH5 2.7 are documented. You accept all hardware and legal responsibility for using these commands.

The second write makes the V-Log menu entry live;  the earlier `0x05F0F2CC` write is associated with persistence. The mechanism storing the setting is **unknown**; we have *not* proven this writes EEPROM specifically.

## Contents

```text
tools/lumix_service.py        Exact, unmodified original @dm4uz3 client
tools/preflight.py            Additional read-only model/firmware/flag checker
docs/WINDOWS.md               Step-by-step Windows setup and commands
docs/LINUX.md                 Linux equivalent
docs/TROUBLESHOOTING.md       Lessons from the second hardware reproduction
docs/TECHNICAL.md             USB frames, addresses, interpretation and limits
docs/REPRODUCTION_REPORT.md   What was actually observed, without personal data
tests/test_protocol.py        Offline golden-frame and preflight tests
NOTICE.md                    Attribution and third-party source rights
LICENSE                      Applies to newly authored project materials only
```

Offline tests: `python -m unittest discover -s tests -v` (does **not** connect to any USB device).

## Attribution and prior work

**Original V-Log L method and USB client: @dm4uz3.** This repository does not claim independent discovery of the memory locations. Full attribution and third-party redistribution notes are in [NOTICE.md](NOTICE.md). The research builds on earlier contributions from [ShaoCI-Hz/lumix-fullframe-reverse](https://github.com/ShaoCI-Hz/lumix-fullframe-reverse), [flickering-star/lumix-firmware-research](https://github.com/flickering-star/lumix-firmware-research), [gavenomix/lumix-gx8-usb-service](https://github.com/gavenomix/lumix-gx8-usb-service) and other researchers listed there.

**No copyrighted camera firmware, license tokens, activation files, per-camera serials, or ROM backups are distributed here.** Not affiliated with Panasonic.

## Publishing to GitHub

This project targets [RCBoater21/GH5-VLog-Unlock](https://github.com/RCBoater21/GH5-VLog-Unlock). See [docs/PUBLISH.md](docs/PUBLISH.md) for publication and connector permissions. Review [SECURITY.md](SECURITY.md) before sharing camera logs.
