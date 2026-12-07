# Troubleshooting

## Windows still shows `USB\VID_04DA&PID_2382`

Windows is seeing the GH5's **normal** USB connection, not the vendor service interface. Do not install a WinUSB driver on `2382`.

1. Unplug USB. Use Setup → USB Mode → **Select on connection** if the camera is automatically choosing a normal PC mode.
2. Power off, set **P** and drive **Single**; hold **Playback + AF/AE LOCK** while powering on.
3. The `ROM BACKUP` menu appears only during the special boot on at least one tested GH5. Its appearance is evidence of the hidden menu, but **check the PID** independently.
4. Connect USB without manually choosing PC Storage or Tether. Inspect Windows again.

## `04DA:2370`, but Windows status is Error / Code 28

Windows found the correct service device but has not bound a usable driver. Install **WinUSB** using [Zadig](https://zadig.akeo.ie/), verifying the device's exact USB ID is `04DA:2370`. **Never select `04DA:2382`.** If Zadig already shows WinUSB → WinUSB, do not reinstall reflexively.

## `usb.core.USBError: [Errno 13] Access denied`

Close any prior GH5 Windows utility and its background executable—not just the browser tab—and close Zadig or another USB service client. Only one application should hold the interface. Re-run the read-only command before attempting writes. In the second GH5 reproduction, this resolved the error. If it persists, verify the actual WinUSB binding and backend instead of changing write parameters.

## `No backend available`

Install `libusb-package` on Windows and add its DLL folder to the current PowerShell PATH (see `docs/WINDOWS.md`). On Linux, ensure the OS has libusb 1.0 available.

## Script detects device but read fails

Check direct USB cable, stable power, camera on, correct PID, and that no other process owns the interface. Do not blindly increase writes or retry a write that failed mid-transaction; the camera's memory state is unknown after a transport failure.

## Firmware mismatch or nonzero activation state

Stop. This project intentionally documents only unactivated GH5 firmware **2.7**. If your camera is already enabled, there is no reason to repeat the writes.

## ROM BACKUP menu caution

`DSC → SD` is the camera-to-card backup direction. **Do not select `SD → DSC`, FORCE, initialization, or restore functions** as part of these steps. Keep independent copies of all backup files away from the SD card.
