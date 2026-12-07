# Linux walkthrough

This is the platform used in the original researcher's report (GH5 firmware 2.7). The **same unmodified Python client** works with Linux libusb.

## Install and set up

On Debian/Ubuntu:

```bash
sudo apt update
sudo apt install python3 python3-venv libusb-1.0-0 udev
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

For other distributions, install libusb 1.0 and Python/PyUSB using the equivalent package manager and a venv.

A desktop system can grant access to the exact GH5 service USB ID with a narrowly scoped udev rule:

```bash
sudo tee /etc/udev/rules.d/70-gh5-service.rules >/dev/null <<'EOF'
SUBSYSTEM=="usb", ATTR{idVendor}=="04da", ATTR{idProduct}=="2370", MODE="0660", TAG+="uaccess"
EOF
sudo udevadm control --reload-rules
```

Then unplug and reconnect the GH5 in service mode. This rule may depend on the desktop session/logind configuration; on headless Linux, use an appropriately permissioned device group. **Do not use a rule that matches all Panasonic devices.**

## Enter service mode and verify

Unplug USB and turn off the camera. Set main dial **P**, drive dial **Single**; press and hold **Playback + AF/AE LOCK** while switching the camera on. Insert SD card in slot 1 and have a charged battery. After boot, connect USB. Confirm:

```bash
lsusb | grep -i '04da:2370'
python3 tools/lumix_service.py --read 0x0402C000
python3 tools/preflight.py
```

The read-only preflight must report the exact GH5 model, firmware `0x0270`, and zero activation flags before using the documented write procedure.

In the service menu, consider `ROM BACKUP → DSC→SD` and save copies of the output off the camera. **Never use `SD→DSC` or FORCE as part of this process.**

## Experimental procedure (firmware 2.7 only)

Execute the commands **separately**, checking that the first succeeded:

```bash
python3 tools/lumix_service.py --write 0x05F0F2CC 0x0001
python3 tools/lumix_service.py --write 0x04030000 0x0001
sleep 30
```

Power off **normally**, restart, and look for `Photo Style → V-Log L`. Battery-removal persistence was reported on two separate GH5 2.7 setups, but no guarantee exists for additional units.

If either write errors, **stop**. Do not blindly retry. No other firmware revision or camera model is documented as supported.
