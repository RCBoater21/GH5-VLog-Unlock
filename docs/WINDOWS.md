# Windows 10/11 walkthrough

The following is the platform used in the second verified GH5 2.7 activation. **No GUI is required.** These examples assume PowerShell in the repository folder.

## Install Python, PyUSB and libusb

Install 64-bit Python 3 from [python.org](https://www.python.org/downloads/windows/). Open PowerShell and run:

```powershell
py -m pip install -r .\requirements-windows.txt
$libusbDir = py -c "import libusb_package; print(libusb_package.get_library_path().parent)"
$env:PATH = "$libusbDir;$env:PATH"
```

The final line applies to the **current PowerShell session only**. If you reopen PowerShell, run it again before using the original client. See PyUSB's [Windows/libusb FAQ](https://github.com/pyusb/pyusb/blob/master/docs/faq.rst).

## Boot the GH5 service interface

1. Charge battery and insert SD card in slot 1. Remove USB before powering off.
2. Set mode dial **P** and drive dial **Single** (one rectangle, not burst/timer/6K Photo).
3. Hold **Playback** and **AF/AE LOCK** together; switch camera ON while holding both, then release.
4. The special menu may show `ROM BACKUP`. **Do not select any restore action.**
5. Connect USB to the computer. If the camera offers a USB mode prompt, **do not choose normal PC Storage/Tether**; check Windows' enumerated ID first. You can try Setup → USB Mode → **Select on connection** before the next service-mode boot if it keeps reverting to normal USB.

In PowerShell, check the vendor/product ID:

```powershell
Get-PnpDevice -PresentOnly |
  Where-Object { $_.InstanceId -match 'VID_04DA' } |
  Format-Table Status, Class, FriendlyName, InstanceId -AutoSize
```

**Proceed only if you see `VID_04DA&PID_2370`.** `PID_2382` is not the target. If `2370` shows Error/Code 28, use [Zadig](https://zadig.akeo.ie/) to install **WinUSB** for exactly `04DA:2370`, not `2382`. Re-check status afterward. If WinUSB is already installed, don't reinstall it without evidence.

## Confirm read-only USB access

Close any other GH5 service application and Zadig. Run:

```powershell
py .\tools\lumix_service.py --read 0x0402C000
```

A confirmed GH5 returned `read 0x0402c000: 1024 bytes` followed by a hexadecimal response beginning with the ASCII encodings of `Panasonic` and `DC-GH5`. The `reply head` varies; **do not require a specific response head** beyond the original script's validation.

Run the stronger read-only check:

```powershell
py .\tools\preflight.py
```

Continue only if the model is `DC-GH5`, firmware halfword is `0x0270` (v2.7), both activation state halfwords are `0x0000`, and the preflight says `YES`.

## Back up settings before any writes

From the camera's service menu, use `ROM BACKUP → DSC→SD` only. Save copies of `GH5U.TXT`, `GH5F.TXT` and `GH5A.TXT` if the camera produces them. The backup option is not a verified recovery guarantee. Do not run `SD→DSC`, FORCE, or any restore operation.

## Two documented writes — potentially irreversible

**WARNING:** Both commands below write real camera memory. They are specific to the originally researched GH5 firmware 2.7 and have been reported successful on two cameras; there is still a possibility of freeze, corruption, or other damage. There is no supported undo procedure. Do not run them on an unknown state or as a repeated test.

Execute **in order**, waiting for the first command to finish successfully before proceeding:

```powershell
py .\tools\lumix_service.py --write 0x05F0F2CC 0x0001
py .\tools\lumix_service.py --write 0x04030000 0x0001
Start-Sleep -Seconds 30
```

The script prints a warning and the camera reply after each write. **If the first command errors, do not run the second.** If either command times out, do not retry blindly because the memory state may already have changed.

Turn camera OFF **normally with its power switch** after the wait. Turn it back ON normally (not service mode). Check `Photo Style → V-Log L`. If present, try a short recording. Optionally confirm persistence after an ordinary shutdown and battery removal. **Do not pull the battery as the initial shutdown.**

If the camera reports already activated, do not repeat writes.
