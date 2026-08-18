"""Regression tests for binary protocol framing and property decoding."""

from __future__ import annotations

import struct
import unittest

from support import load_module

protocol = load_module("protocol")


class ProtocolTests(unittest.TestCase):
    """Verify the wire format independently of a Home Assistant installation."""

    def test_message_round_trip(self) -> None:
        payload = protocol.make_payload([(6, 0x2020, 0x20, b"\x02")])
        frame = protocol.encode_message(7, 12, 4, 8, payload=payload)
        decoded, next_offset = protocol.decode_message(frame)

        self.assertIsNotNone(decoded)
        self.assertEqual(decoded["code"], 7)
        self.assertEqual(decoded["token"], 12)
        self.assertEqual(decoded["src"], 4)
        self.assertEqual(decoded["dst"], 8)
        self.assertEqual(decoded["payload"], payload)
        self.assertEqual(next_offset, len(frame))

    def test_incomplete_frame_is_buffered(self) -> None:
        frame = protocol.encode_message(1, 2, 3, 4, payload=b"\x00\x00")
        decoded, next_offset = protocol.decode_message(frame[:-1])
        self.assertIsNone(decoded)
        self.assertEqual(next_offset, 0)

    def test_float_property_round_trip(self) -> None:
        raw_value = struct.pack("<f", 1.6)
        payload = protocol.make_payload([(9, 0x2011, 0x20, raw_value)])
        decoded = protocol.parse_payload(payload)
        self.assertEqual(len(decoded), 1)
        self.assertEqual(decoded[0][:3], (9, 0x2011, 0x20))
        self.assertAlmostEqual(struct.unpack("<f", decoded[0][3])[0], 1.6)

    def test_truncated_variable_property_is_ignored(self) -> None:
        malformed = b"\x01\x00\x0e\x20\x04\x00\x05\x00ab"
        self.assertEqual(protocol.parse_payload(malformed), [])

    def test_truncated_length_prefix_is_ignored(self) -> None:
        malformed = b"\x01\x00\x0e\x20\x04\x00\x05"
        self.assertEqual(protocol.parse_payload(malformed), [])


if __name__ == "__main__":
    unittest.main()
