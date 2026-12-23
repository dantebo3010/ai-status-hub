"""Offline tests for deterministic provider timestamp parsing."""

import os
import time
import unittest
from datetime import datetime, timezone

from monitor import parse_datetime


class ParseDatetimeTests(unittest.TestCase):
    def setUp(self):
        self._tz = os.environ.get("TZ")

    def tearDown(self):
        if self._tz is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = self._tz
        if hasattr(time, "tzset"):
            time.tzset()

    def test_offset_free_timestamps_are_unavailable_in_any_local_zone(self):
        values = [
            "2026-12-23T01:02:03",
            "Wed, 23 Dec 2026 01:02:03",
            "Wed, 23 Dec 2026 01:02:03 -0000",
        ]
        for zone in ("UTC", "America/New_York", "Asia/Tokyo"):
            os.environ["TZ"] = zone
            if hasattr(time, "tzset"):
                time.tzset()
            for value in values:
                with self.subTest(zone=zone, value=value):
                    self.assertIsNone(parse_datetime(value))

    def test_timestamps_with_offsets_still_convert_to_utc(self):
        expected = datetime(2026, 12, 23, 1, 2, 3, tzinfo=timezone.utc)
        for value in (
            "2026-12-23T01:02:03Z",
            "2026-12-23T08:02:03+07:00",
            "Wed, 23 Dec 2026 01:02:03 +0000",
            "Wed, 23 Dec 2026 01:02:03 GMT",
        ):
            with self.subTest(value=value):
                self.assertEqual(parse_datetime(value), expected)


if __name__ == "__main__":
    unittest.main()
