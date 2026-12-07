#!/usr/bin/env python3
"""Read-only preflight for the documented Panasonic DC-GH5 v2.7 USB service mode.

Does not write memory. Uses the exact unmodified contributor USB transport.
"""
from __future__ import annotations

import struct
import sys
from lumix_service import Service

MODEL_BLOCK = 0x0402C000
VERSION_BLOCK = 0x04070000
VLOG_FLAG_BLOCK = 0x04030000
SAVE_FLAG_BLOCK = 0x05F0F000
SAVE_FLAG_OFFSET = 0x2CC


def payload(frame: bytes) -> bytes:
    """Contributor block read returns a 1030-byte frame with a 1024-byte payload."""
    if len(frame) != 1030:
        raise ValueError(f"unexpected response length: {len(frame)}")
    return frame[4:1028]


def interpret(model: bytes, version: bytes, vlog: bytes, save: bytes) -> dict:
    """Interpret read-only 1 KiB payloads; no USB calls or camera writes."""
    manufacturer = model[:32].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    camera = model[32:64].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    fw = struct.unpack_from("<H", version, 0)[0]
    vlog_state = struct.unpack_from("<H", vlog, 0)[0]
    save_state = struct.unpack_from("<H", save, SAVE_FLAG_OFFSET)[0]
    eligible = manufacturer == "Panasonic" and camera == "DC-GH5" and fw == 0x0270 and vlog_state == 0 and save_state == 0
    return {"manufacturer": manufacturer, "model": camera, "firmware_raw": fw,
            "vlog_flag": vlog_state, "save_flag": save_state, "matches_researched_state": eligible}


def main() -> int:
    service = Service()
    try:
        result = interpret(
            payload(service.read_block(MODEL_BLOCK)),
            payload(service.read_block(VERSION_BLOCK)),
            payload(service.read_block(VLOG_FLAG_BLOCK)),
            payload(service.read_block(SAVE_FLAG_BLOCK)),
        )
    finally:
        service.close()
    print("Panasonic GH5 — read-only preflight")
    print("Manufacturer:", result["manufacturer"])
    print("Model:", result["model"])
    print("Firmware halfword: 0x%04X" % result["firmware_raw"])
    print("Live V-Log flag: 0x%04X" % result["vlog_flag"])
    print("Save-related flag: 0x%04X" % result["save_flag"])
    print("Matches documented GH5 2.7 unactivated state:", "YES" if result["matches_researched_state"] else "NO")
    if not result["matches_researched_state"]:
        print("STOP: do not follow the documented write commands on this state.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
