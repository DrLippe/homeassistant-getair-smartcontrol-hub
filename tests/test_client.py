"""Regression tests for zone discovery, native speeds, and state decoding."""

from __future__ import annotations

import struct
import unittest
from unittest.mock import Mock

from support import load_module

const = load_module("const")
client = load_module("client")


class ZoneDiscoveryTests(unittest.TestCase):
    """Preserve the observed multi-zone UUID discovery behavior."""

    def test_discovers_all_three_zone_addresses(self) -> None:
        connection = client.FlakeClient("127.0.0.1")
        captured_payload = bytes.fromhex(
            "01 00 0c 00 0d 00 1e 00 "
            "08 00 01 00 05 10 02 00 08 00 "
            "08 00 01 00 05 10 02 00 0a 00 "
            "08 00 01 00 05 10 02 00 0c 00"
        )
        self.assertEqual(
            connection._extract_object_addresses(captured_payload), [8, 10, 12]
        )

    def test_duplicate_addresses_are_deduplicated(self) -> None:
        connection = client.FlakeClient("127.0.0.1")
        connection.request = Mock(
            return_value={"has_payload": True, "payload": b"ignored"}
        )
        connection._extract_object_addresses = Mock(return_value=[12, 8, 8, 10])
        self.assertEqual(connection.query_uuid(bytes(16)), [8, 10, 12])


class FanStageTests(unittest.TestCase):
    """Verify that fan stage conversions never coerce stages to integers."""

    def test_exact_stage_one_point_six(self) -> None:
        self.assertEqual(client.stage_to_percentage(1.6), 40)
        self.assertAlmostEqual(client.percentage_to_stage(40), 1.6)

    def test_supported_stage_range(self) -> None:
        cases = [(0.0, 0), (0.5, 12), (1.0, 25), (1.6, 40), (2.0, 50), (4.0, 100)]
        for stage, percentage in cases:
            with self.subTest(stage=stage):
                self.assertEqual(client.stage_to_percentage(stage), percentage)

    def test_percentages_below_minimum_use_minimum_stage(self) -> None:
        self.assertEqual(client.percentage_to_stage(1), const.MIN_STAGE)

    def test_percentages_above_maximum_are_clamped(self) -> None:
        self.assertEqual(client.percentage_to_stage(120), const.MAX_STAGE)

    def test_zero_percentage_switches_zone_off(self) -> None:
        self.assertEqual(client.percentage_to_stage(0), 0.0)


class PropertyDecodingTests(unittest.TestCase):
    """Verify decoding of values observed in SmartControl captures."""

    def test_float_value(self) -> None:
        state = {(8, const.PID_SPEED): (9, struct.pack("<f", 1.6))}
        self.assertAlmostEqual(client._f32(state, (8, const.PID_SPEED)), 1.6)

    def test_operating_hours(self) -> None:
        state = {(6, const.PID_SYS_RUN_HOURS): (4, struct.pack("<I", 624))}
        self.assertEqual(client._u32(state, (6, const.PID_SYS_RUN_HOURS)), 624)

    def test_null_terminated_firmware(self) -> None:
        state = {(6, const.PID_SYS_FIRMWARE): (14, b"2.1.1\x00")}
        self.assertEqual(client._str_val(state, (6, const.PID_SYS_FIRMWARE)), "2.1.1")


if __name__ == "__main__":
    unittest.main()
