import unittest

from cpu_scheduling_module import Process
from module3_mlfq import schedule_mlfq_simple, summarize_mlfq


class TestModule3MLFQ(unittest.TestCase):
    def test_hand_worked_mlfq(self):
        # Hand-worked sample: P1 arrives at 0 (burst 5), P2 arrives at 1 (burst 3)
        # q0=2, q1=4, cs_cost=1 -> P1 finishes at 9 (TAT 9, WT 4), P2 finishes at 11 (TAT 10, WT 7)
        processes = [
            Process("P1", 0, 5),
            Process("P2", 1, 3),
        ]
        segments, rows = schedule_mlfq_simple(processes, q0_quantum=2, q1_quantum=4, cs_cost=1)
        summary = summarize_mlfq(rows, segments)

        self.assertEqual(rows[0]["completion"], 9)
        self.assertEqual(rows[0]["turnaround"], 9)
        self.assertEqual(rows[0]["waiting"], 4)

        self.assertEqual(rows[1]["completion"], 11)
        self.assertEqual(rows[1]["turnaround"], 10)
        self.assertEqual(rows[1]["waiting"], 7)

        self.assertEqual(summary["context_switches"], 3)
        self.assertEqual(summary["avg_turnaround"], 9.5)
        self.assertEqual(summary["avg_waiting"], 5.5)


if __name__ == "__main__":
    unittest.main()