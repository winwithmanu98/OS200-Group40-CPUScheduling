"""Hand-worked unit tests for the CPU scheduling module.
Module owner: OBENG ERIC MANU
"""

import unittest

from cpu_scheduling_module import fcfs, sjf, srtf


JOBS = [
    {"pid": "P1", "arrival": 0, "burst": 7},
    {"pid": "P2", "arrival": 2, "burst": 4},
    {"pid": "P3", "arrival": 4, "burst": 1},
]


class SchedulingTests(unittest.TestCase):
    def test_fcfs_hand_worked_schedule_and_metrics(self):
        result = fcfs(JOBS)
        self.assertEqual(
            [(s["start"], s["end"], s["pid"]) for s in result["schedule"]],
            [(0, 7, "P1"), (7, 11, "P2"), (11, 12, "P3")],
        )
        self.assertEqual([p["waiting"] for p in result["processes"]], [0, 5, 7])
        self.assertEqual([p["turnaround"] for p in result["processes"]], [7, 9, 8])
        self.assertEqual(result["average_waiting"], 4.0)
        self.assertEqual(result["average_turnaround"], 8.0)

    def test_sjf_hand_worked_schedule_and_metrics(self):
        result = sjf(JOBS)
        self.assertEqual(
            [(s["start"], s["end"], s["pid"]) for s in result["schedule"]],
            [(0, 7, "P1"), (7, 8, "P3"), (8, 12, "P2")],
        )
        self.assertEqual([p["waiting"] for p in result["processes"]], [0, 6, 3])
        self.assertEqual([p["turnaround"] for p in result["processes"]], [7, 10, 4])
        self.assertEqual(result["average_waiting"], 3.0)
        self.assertEqual(result["average_turnaround"], 7.0)

    def test_srtf_hand_worked_preemptions_and_metrics(self):
        result = srtf(JOBS)
        self.assertEqual(
            [(s["start"], s["end"], s["pid"]) for s in result["schedule"]],
            [(0, 2, "P1"), (2, 4, "P2"), (4, 5, "P3"), (5, 7, "P2"), (7, 12, "P1")],
        )
        self.assertEqual([p["waiting"] for p in result["processes"]], [5, 1, 0])
        self.assertEqual([p["turnaround"] for p in result["processes"]], [12, 5, 1])
        self.assertEqual(result["average_waiting"], 2.0)
        self.assertEqual(result["average_turnaround"], 6.0)

    def test_idle_period_before_first_arrival(self):
        result = fcfs([{"pid": "P1", "arrival": 3, "burst": 2}])
        self.assertEqual(
            [(s["start"], s["end"], s["pid"]) for s in result["schedule"]],
            [(0, 3, "IDLE"), (3, 5, "P1")],
        )
        self.assertEqual(result["average_waiting"], 0.0)


if __name__ == "__main__":
    unittest.main()
