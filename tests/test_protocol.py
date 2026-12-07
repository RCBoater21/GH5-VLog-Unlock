"""Offline tests. Never open USB hardware and never issue a real memory write."""
import sys
import types
import unittest

# For test-only imports in environments without PyUSB installed.
try:
    import usb.core  # type: ignore
except ImportError:
    usb = types.ModuleType("usb")
    usb.__path__ = []
    usb_core = types.ModuleType("usb.core")
    usb_util = types.ModuleType("usb.util")
    usb.core = usb_core
    usb.util = usb_util
    sys.modules["usb"] = usb
    sys.modules["usb.core"] = usb_core
    sys.modules["usb.util"] = usb_util

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import lumix_service as original
import preflight


class ProtocolTests(unittest.TestCase):
    def test_save_flag_write_bytes(self):
        self.assertEqual(original.short_frame(0x9C, bytes.fromhex("ccf2f0050100")),
                         bytes.fromhex("0800ff9cccf2f0050100000000004f00"))

    def test_vlog_gate_write_bytes(self):
        self.assertEqual(original.short_frame(0x9C, bytes.fromhex("000003040100")),
                         bytes.fromhex("0800ff9c00000304010000000000a300"))

    def test_block_read_packet(self):
        p = original.block_frame(0x0402C000, 0x0402C400)
        self.assertEqual(len(p), 1030)
        self.assertEqual(p[:12], bytes.fromhex("0100ff5c00c0020400c40204"))
        self.assertEqual(p[-1], 0)
        self.assertEqual(p[-2], sum(p[1:-2]) & 0xff)

    def test_checksum_corruption_detected(self):
        reply = bytearray(original.short_frame(0x01))
        original.validate(bytes(reply), 0x08)
        reply[14] ^= 1
        with self.assertRaisesRegex(ValueError, "checksum"):
            original.validate(bytes(reply), 0x08)

    def test_wrong_type_rejected(self):
        with self.assertRaisesRegex(ValueError, "type byte"):
            original.validate(original.short_frame(0x01), 0x01)

    def test_interpret_valid_preflight(self):
        model = bytearray(1024)
        model[:9] = b"Panasonic"
        model[32:38] = b"DC-GH5"
        version = bytearray(1024)
        version[0:2] = bytes.fromhex("7002")
        vlog = bytearray(1024)
        save = bytearray(1024)
        r = preflight.interpret(model, version, vlog, save)
        self.assertTrue(r["matches_researched_state"])
        self.assertEqual(r["firmware_raw"], 0x270)

    def test_firmware_mismatch_rejected(self):
        model = bytearray(1024)
        model[:9] = b"Panasonic"
        model[32:38] = b"DC-GH5"
        version = bytearray(1024)
        version[0:2] = bytes.fromhex("8002")
        r = preflight.interpret(model, version, bytearray(1024), bytearray(1024))
        self.assertFalse(r["matches_researched_state"])

    def test_nonzero_flag_rejected(self):
        model = bytearray(1024)
        model[:9] = b"Panasonic"
        model[32:38] = b"DC-GH5"
        version = bytearray(1024)
        version[0:2] = bytes.fromhex("7002")
        save = bytearray(1024)
        save[0x2cc:0x2ce] = bytes.fromhex("0100")
        r = preflight.interpret(model, version, bytearray(1024), save)
        self.assertFalse(r["matches_researched_state"])


if __name__ == "__main__":
    unittest.main()
