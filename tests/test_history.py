"""Zakres dat historii aktywności (ms-activities/v2 .../history?start=&end=), format jak w apce (ga.java):
date-time z offsetem, bez milisekund. Uruchom: python3 -m unittest tests/test_history.py"""
import datetime as dt
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import play24lib as lib

ISO_RE = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$"


class HistoryRange(unittest.TestCase):
    def test_dates_expand_to_full_local_days(self):
        q = lib.history_range("2026-11-27", "2026-12-04")
        self.assertRegex(q["start"], ISO_RE)
        self.assertRegex(q["end"], ISO_RE)
        self.assertTrue(q["start"].startswith("2026-11-27T00:00:00"))
        self.assertTrue(q["end"].startswith("2026-12-04T23:59:59"))

    def test_default_is_last_7_days_ending_today(self):
        q = lib.history_range(today=dt.date(2026, 12, 4))
        self.assertTrue(q["start"].startswith("2026-11-28T00:00:00"))
        self.assertTrue(q["end"].startswith("2026-12-04T23:59:59"))

    def test_only_date_to_moves_default_window(self):
        q = lib.history_range(date_to="2026-11-10")
        self.assertTrue(q["start"].startswith("2026-11-04T00:00:00"))
        self.assertTrue(q["end"].startswith("2026-11-10T23:59:59"))

    def test_only_date_from_ends_today(self):
        q = lib.history_range(date_from="2026-12-01", today=dt.date(2026, 12, 4))
        self.assertTrue(q["start"].startswith("2026-12-01T00:00:00"))
        self.assertTrue(q["end"].startswith("2026-12-04T23:59:59"))

    def test_iso_datetime_with_offset_kept_verbatim(self):
        q = lib.history_range("2026-11-27T06:30:00+01:00", "2026-11-27T18:00:00.123+01:00")
        self.assertEqual(q, {"start": "2026-11-27T06:30:00+01:00", "end": "2026-11-27T18:00:00+01:00"})

    def test_accepts_date_objects(self):
        q = lib.history_range(dt.date(2026, 11, 27), dt.date(2026, 11, 27))
        self.assertTrue(q["start"].startswith("2026-11-27T00:00:00"))
        self.assertTrue(q["end"].startswith("2026-11-27T23:59:59"))

    def test_rejects_reversed_range(self):
        with self.assertRaises(ValueError):
            lib.history_range("2026-12-04", "2026-11-27")

    def test_rejects_garbage(self):
        with self.assertRaises(ValueError):
            lib.history_range("27.11.2026", "2026-12-04")


class HistoryCall(unittest.TestCase):
    def test_sends_start_end_query(self):
        calls = []
        c = lib.Play24.__new__(lib.Play24)
        c.raw = lambda *a, **kw: calls.append((a, kw)) or {"history": []}
        c.history("2026-11-27", "2026-12-04")
        (args, kw), = calls
        self.assertEqual(args, ("GET", "ms-activities", 2, "activities/{userId}/history"))
        self.assertEqual(set(kw["query"]), {"start", "end"})


if __name__ == "__main__":
    unittest.main()
