# Tests for Module 2: Round Robin and Priority with aging
# Owner: Acheampong Okyere Emmanuel

import unittest

from module2_rr_priority import priority_aging, round_robin

EXAMPLE = [
    {"pid": "P1", "arrival": 0, "burst": 7, "priority": 3},
    {"pid": "P2", "arrival": 2, "burst": 4, "priority": 1},
    {"pid": "P3", "arrival": 4, "burst": 1, "priority": 2},
]


def order(result):
    return [s["pid"] for s in result["schedule"]]


class TestRoundRobin(unittest.TestCase):
    def test_hand_worked_quantum_2(self):
        result = round_robin(EXAMPLE, quantum=2)
        self.assertEqual(order(result), ["P1", "P2", "P1", "P3", "P2", "P1"])
        self.assertAlmostEqual(result["average_waiting"], 10 / 3, places=2)
        self.assertAlmostEqual(result["average_turnaround"], 22 / 3, places=2)
        self.assertAlmostEqual(result["average_response"], 2 / 3, places=2)

    def test_idle_gap_at_start(self):
        jobs = [{"pid": "P1", "arrival": 5, "burst": 3}]
        result = round_robin(jobs, quantum=2)
        self.assertEqual(order(result), ["IDLE", "P1"])
        self.assertEqual(result["schedule"][1]["end"], 8)

    def test_invalid_quantum(self):
        with self.assertRaises(ValueError):
            round_robin(EXAMPLE, quantum=0)


class TestPriorityAging(unittest.TestCase):
    def test_hand_worked_no_preemption(self):
        result = priority_aging(EXAMPLE, aging_interval=5)
        self.assertEqual(order(result), ["P1", "P2", "P3"])
        self.assertAlmostEqual(result["average_waiting"], 4.0, places=2)
        self.assertAlmostEqual(result["average_turnaround"], 8.0, places=2)

    def test_aging_changes_the_order(self):
        jobs = [
            {"pid": "P1", "arrival": 0, "burst": 10, "priority": 1},
            {"pid": "P2", "arrival": 1, "burst": 2, "priority": 5},
            {"pid": "P3", "arrival": 9, "burst": 2, "priority": 3},
        ]
        no_aging = priority_aging(jobs, aging_interval=0)
        with_aging = priority_aging(jobs, aging_interval=2)
        self.assertEqual(order(no_aging), ["P1", "P3", "P2"])
        self.assertEqual(order(with_aging), ["P1", "P2", "P3"])


if __name__ == "__main__":
    unittest.main()