#!/usr/bin/env python3
"""Client for the Lumix vendor service interface (04da:2370).

Protocol documented by flickering-star/lumix-firmware-research:
  prepare OUT: vendor ctrl transfer 0x40/0/0, wIndex 0, wLength 0
  send a frame on bulk OUT 0x01
  prepare IN: same control with wIndex 1
  read 1 byte response type
  prepare IN again, read the full frame (type byte included)

Reads: 0x38 (settings word), 0x35 (indexed buffer word), 0x5c (1 KiB block).
Writes: 0x9c (2-byte RAM write).

The write opcode is REAL. A wrong address can freeze the body (battery pull
recovers) or corrupt state. Service mode only. Use at your own risk.
"""
from __future__ import annotations

import argparse
import struct
import sys
import time

import usb.core
import usb.util

VID = 0x04DA
PID = 0x2370

EP_OUT = 0x01
EP_IN = 0x82


# ---------------------------------------------------------------- framing

def checksum(data: bytes) -> int:
    return sum(data[1:-2]) & 0xFF


def short_frame(op: int, payload: bytes = b"") -> bytes:
    """16-byte request frame, class 8: 08 00 ff <op> <payload...> <sum> 00"""
    body = bytearray(16)
    body[0] = 0x08
    body[1] = 0x00
    body[2] = 0xFF
    body[3] = op
    body[4:4 + len(payload)] = payload
    body[14] = checksum(body)
    body[15] = 0x00
    return bytes(body)


def block_frame(start: int, end: int) -> bytes:
    """1030-byte request frame, class 1: 01 00 ff 5c <start> <end> ... <sum> 00"""
    body = bytearray(1030)
    body[0] = 0x01
    body[1] = 0x00
    body[2] = 0xFF
    body[3] = 0x5C
    struct.pack_into("<I", body, 4, start)
    struct.pack_into("<I", body, 8, end)
    body[1028] = checksum(body)
    body[1029] = 0x00
    return bytes(body)


def validate(frame: bytes, expect_type: int) -> None:
    if len(frame) < 4:
        raise ValueError("short frame")
    if frame[0] != expect_type:
        raise ValueError(f"type byte {frame[0]:#04x}, expected {expect_type:#04x}")
    if frame[1:3] != b"\x00\xff":
        raise ValueError(f"sequence bytes {frame[1:3].hex()} differ")
    if frame[-1] != 0:
        raise ValueError("missing terminator")
    if frame[-2] != (sum(frame[1:-2]) & 0xFF):
        raise ValueError("bad checksum")


# ---------------------------------------------------------------- transport

class Service:
    def __init__(self, pause: float = 0.10) -> None:
        dev = usb.core.find(idVendor=VID, idProduct=PID)
        if dev is None:
            raise SystemExit("no 04da:2370 device - enter service mode first")
        self.dev = dev
        self.pause = pause
        self.prepares = 0
        try:
            dev.set_configuration()
        except usb.core.USBError:
            pass  # already configured
        usb.util.claim_interface(dev, 0)

    def prepare(self, index: int) -> None:
        self.dev.ctrl_transfer(0x40, 0, 0, index, None, timeout=1500)
        self.prepares += 1

    def transact(self, request: bytes, kind: int, size: int) -> bytes:
        self.prepare(0)
        self.dev.write(EP_OUT, request, timeout=1500)
        time.sleep(self.pause)
        self.prepare(1)
        got = bytes(self.dev.read(EP_IN, 1, timeout=1500))
        if got != bytes([kind]):
            raise ValueError(f"response type {got.hex()}, expected {kind:#04x}")
        self.prepare(1)
        frame = bytes(self.dev.read(EP_IN, size, timeout=1500))
        if len(frame) != size:
            raise ValueError(f"read {len(frame)} bytes, expected {size}")
        validate(frame, kind)
        return frame

    def settings_word(self, index: int, area: int = 0x20) -> bytes:
        payload = struct.pack("<H", index) + bytes([area])
        return self.transact(short_frame(0x38, payload), 0x08, 16)

    def buffer_word(self, index: int, selector: int) -> bytes:
        payload = struct.pack("<H", index) + bytes([selector])
        return self.transact(short_frame(0x35, payload), 0x08, 16)

    def read_block(self, start: int) -> bytes:
        return self.transact(block_frame(start, start + 1024), 0x01, 1030)

    def write_word(self, addr: int, value: int) -> bytes:
        payload = struct.pack("<I", addr) + struct.pack("<H", value & 0xFFFF)
        return self.transact(short_frame(0x9C, payload), 0x08, 16)

    def close(self) -> None:
        usb.util.release_interface(self.dev, 0)
        usb.util.dispose_resources(self.dev)


# ---------------------------------------------------------------- commands

def main() -> int:
    ap = argparse.ArgumentParser(description="read-only Lumix service probe")
    ap.add_argument("--id", action="store_true", help="0x38 settings read, index 0x3f80 area 0x20")
    ap.add_argument("--buffer", nargs=2, metavar=("INDEX", "SELECTOR"),
                    help="0x35 indexed buffer read, hex index and selector")
    ap.add_argument("--read", metavar="ADDR", help="0x5c 1 KiB read at a hex address")
    ap.add_argument("--dump", nargs=2, metavar=("ADDR", "LEN"), help="repeat 0x5c reads")
    ap.add_argument("--out", help="write --dump payloads here")
    ap.add_argument("--scan", nargs=3, metavar=("START", "END", "STEP"),
                    help="read 1 KiB at each step, print vector-table / string hits")
    ap.add_argument("--write", nargs=2, metavar=("ADDR", "VALUE"),
                    help="0x9c 2-byte RAM write (REAL; hex address and value)")
    ap.add_argument("--pause", type=float, default=0.10,
                    help="seconds between request and response (default 0.10)")
    ap.add_argument("--retries", type=int, default=3, help="retries per block")
    args = ap.parse_args()

    svc = Service(pause=args.pause)
    try:
        if args.id:
            reply = svc.settings_word(0x3F80)
            print("reply:", reply.hex())
            print("op:", f"{reply[3]:#04x}", "bytes4..13:", reply[4:14].hex())

        if args.buffer:
            index = int(args.buffer[0], 0)
            selector = int(args.buffer[1], 0)
            reply = svc.buffer_word(index, selector)
            print("reply:", reply.hex())
            print("op:", f"{reply[3]:#04x}", "status:", f"{reply[4]:#04x}",
                  "value:", reply[4:6].hex())

        if args.read:
            start = int(args.read, 0)
            reply = svc.read_block(start)
            data = reply[4:4 + 1024]
            print(f"read {start:#010x}: {len(data)} bytes")
            print("first 64:", data[:64].hex())
            print("reply head:", reply[:16].hex())

        if args.write:
            addr = int(args.write[0], 0)
            value = int(args.write[1], 0)
            print("WARNING: 0x9c writes real memory; a wrong address can "
                  "freeze or corrupt the body", file=sys.stderr)
            reply = svc.write_word(addr, value)
            print(f"write {addr:#010x} <- {value:#06x}")
            print("reply:", reply.hex())

        if args.scan:
            import struct as _s
            start = int(args.scan[0], 0)
            end = int(args.scan[1], 0)
            step = int(args.scan[2], 0)
            needles = (b"V-Log", b"VLOG", b"SERIAL", b"ACTIVE", b"LUMIX", b"SFU1")
            for addr in range(start, end, step):
                data = svc.read_block(addr)[4:4 + 1024]
                words = _s.unpack_from("<8I", data)
                score = sum(1 for w in words
                            if (w & 0xFF000000) == 0xEA000000
                            or (w & 0xFFFFF000) == 0xE59FF000)
                hit = [n.decode() for n in needles if n in data]
                if score >= 4 or hit:
                    print(f"{addr:#010x} vec={score} str={hit} {data[:24].hex()}", flush=True)
            print("scan done")

        if args.dump:
            start = int(args.dump[0], 0)
            length = int(args.dump[1], 0)
            done = 0
            fh = open(args.out, "r+b") if args.out and __import__("os").path.exists(args.out) else None
            if fh is not None:
                fh.seek(0, 2)
                done = min(fh.tell(), length)
                print(f"resuming at +{done:#x}", flush=True)
            elif args.out:
                fh = open(args.out, "wb")
            try:
                for off in range(done, length, 1024):
                    addr = start + off
                    for attempt in range(1, args.retries + 1):
                        try:
                            data = svc.read_block(addr)[4:4 + 1024]
                            break
                        except Exception as exc:  # noqa: BLE001
                            print(f"{addr:#010x} attempt {attempt}: {exc}", flush=True)
                            if attempt == args.retries:
                                raise
                            time.sleep(0.25)
                    if fh is not None:
                        fh.write(data)
                        fh.flush()
                    print(f"{addr:#010x}  {data[:16].hex()}", flush=True)
                if fh is not None:
                    print(f"wrote {min(fh.tell(), length)} bytes to {args.out}")
            finally:
                if fh is not None:
                    fh.close()
    finally:
        svc.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
