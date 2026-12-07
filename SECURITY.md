# Security and device-safety considerations

This project issues 16-bit writes to an undocumented vendor service interface on physical hardware. The addresses in this repository were studied **only on the original DC-GH5 firmware 2.7**. Reproduction on other models or firmware can freeze or damage a device.

Please do not publish your camera's serial number, unique board ID, licensing/activation files, EEPROM/ROM backups, proprietary firmware images, or unredacted service dumps in GitHub issues or pull requests. Share a minimal description of model, firmware version, USB VID:PID, test output with private details removed, and whether V-Log persisted after shutdown.

`tools/preflight.py` never writes. `tools/lumix_service.py` is the contributor's unmodified client and **does** expose a general `--write` operation: it is not restricted to the two researched addresses. Never substitute other addresses or force values on unfamiliar hardware.

The downloadable source has no network or telemetry requirement. The initial Windows driver setup may involve Zadig/WinUSB and affects only the identified service USB PID if followed correctly.
