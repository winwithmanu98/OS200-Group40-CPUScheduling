# Tests for the Module 2 data files
# Owner: Acheampong Okyere Emmanuel

import json
import unittest
from pathlib import Path

from module2_rr_priority import priority_aging, round_robin

DATA_DIR = Path(__file__).parent / "data"


def load(name):
    with (DATA_DIR / name).open(encoding="utf-8-sig") as stream:
        return json.load(stream)["processes"]


def order(result):
    return [s["pid"] for s in result["schedule"]]


class TestModule2DataFiles(unittest.TestCase):
    def test_every_file_runs_all_bursts(self):
        names = ("module2_basic.json", "module2_aging.json", "module2_edge_case.json")
        for name in names:
            jobs = load(name)
            total = sum(j["burst"] for j in jobs)
            for result in (round_robin(jobs, 2), priority_aging(jobs, 5)):
                busy = sum(
                    s["end"] - s["start"]
                    for s in result["schedule"]
                    if s["pid"] != "IDLE"
                )
                self.assertEqual(busy, total, name)

    def test_edge_case_idle_gaps_and_tie(self):
        jobs = load("module2_edge_case.json")
        expected = ["IDLE", "P1", "IDLE", "P2", "P3"]
        self.assertEqual(order(round_robin(jobs, 2)), expected)
        self.assertEqual(order(priority_aging(jobs, 5)), expected)

    def test_aging_file_changes_the_order(self):
        jobs = load("module2_aging.json")
        self.assertEqual(order(priority_aging(jobs, 0)), ["P1", "P3", "P2"])
        self.assertEqual(order(priority_aging(jobs, 2)), ["P1", "P2", "P3"])


if __name__ == "__main__":
    unittest.main()