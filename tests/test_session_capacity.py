"""Capacity comparisons preserve unknown movement and transition time."""

import unittest

from backend.services.plan_content import SessionTiming


class SessionCapacityTests(unittest.TestCase):
    def test_known_work_and_unknown_repetitions(self):
        cases = (
            (61, False, "exceeds"),
            (61, True, "exceeds"),
            (60, True, "no_time_for_repetitions"),
            (59, True, "unresolved"),
            (60, False, "known_work_fits"),
            (0, False, "known_work_fits"),
        )
        for known, untimed, expected in cases:
            with self.subTest(known=known, untimed=untimed):
                timing = SessionTiming(1, 60, known, untimed)
                self.assertEqual(timing.seconds_after_known_work, 60 - known)
                self.assertEqual(timing.capacity_status, expected)
