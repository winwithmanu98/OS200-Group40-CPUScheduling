"""CPU scheduling module: FCFS, non-preemptive SJF, and preemptive SRTF.
Module owner: OBENG ERIC MANU

Input jobs are dictionaries with integer ``pid``, ``arrival`` and ``burst`` fields.
The algorithms return a schedule and per-process timing metrics. Ties are resolved
by arrival time, then process ID, to keep results deterministic.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int


@dataclass(frozen=True)
class Segment:
    start: int
    end: int
    pid: str  # "IDLE" means the CPU had no ready process.


def _parse_processes(jobs: Iterable[dict]) -> list[Process]:
    processes = [
        Process(str(job["pid"]), int(job["arrival"]), int(job["burst"]))
        for job in jobs
    ]
    if not processes:
        raise ValueError("At least one process is required")
    if len({p.pid for p in processes}) != len(processes):
        raise ValueError("Process IDs must be unique")
    if any(p.arrival < 0 for p in processes):
        raise ValueError("Arrival times must be non-negative")
    if any(p.burst <= 0 for p in processes):
        raise ValueError("Burst times must be positive")
    return processes


def _append_segment(schedule: list[Segment], start: int, end: int, pid: str) -> None:
    """Append an interval, merging it with the previous interval if possible."""
    if schedule and schedule[-1].pid == pid and schedule[-1].end == start:
        previous = schedule[-1]
        schedule[-1] = Segment(previous.start, end, pid)
    else:
        schedule.append(Segment(start, end, pid))


def _result(processes: list[Process], schedule: list[Segment]) -> dict:
    completion = {}
    first_start = {}
    for segment in schedule:
        if segment.pid == "IDLE":
            continue
        first_start.setdefault(segment.pid, segment.start)
        completion[segment.pid] = segment.end

    rows = []
    for process in sorted(processes, key=lambda p: (p.arrival, p.pid)):
        finish = completion[process.pid]
        turnaround = finish - process.arrival
        waiting = turnaround - process.burst
        response = first_start[process.pid] - process.arrival
        rows.append({
            "pid": process.pid,
            "arrival": process.arrival,
            "burst": process.burst,
            "completion": finish,
            "turnaround": turnaround,
            "waiting": waiting,
            "response": response,
        })

    return {
        "schedule": [
            {"start": s.start, "end": s.end, "pid": s.pid} for s in schedule
        ],
        "processes": rows,
        "average_waiting": sum(r["waiting"] for r in rows) / len(rows),
        "average_turnaround": sum(r["turnaround"] for r in rows) / len(rows),
        "average_response": sum(r["response"] for r in rows) / len(rows),
    }


def fcfs(jobs: Iterable[dict]) -> dict:
    """First Come, First Served: non-preemptive, ordered by arrival time."""
    processes = _parse_processes(jobs)
    ordered = sorted(processes, key=lambda p: (p.arrival, p.pid))
    schedule = []
    clock = 0
    for process in ordered:
        if clock < process.arrival:
            _append_segment(schedule, clock, process.arrival, "IDLE")
            clock = process.arrival
        _append_segment(schedule, clock, clock + process.burst, process.pid)
        clock += process.burst
    return _result(processes, schedule)


def sjf(jobs: Iterable[dict]) -> dict:
    """Shortest Job First: choose the shortest ready job; never preempt."""
    processes = _parse_processes(jobs)
    remaining = {p.pid: p.burst for p in processes}
    by_pid = {p.pid: p for p in processes}
    schedule = []
    clock = 0

    while remaining:
        ready = [p for p in processes if p.pid in remaining and p.arrival <= clock]
        if not ready:
            next_arrival = min(by_pid[pid].arrival for pid in remaining)
            _append_segment(schedule, clock, next_arrival, "IDLE")
            clock = next_arrival
            continue

        process = min(ready, key=lambda p: (p.burst, p.arrival, p.pid))
        _append_segment(schedule, clock, clock + process.burst, process.pid)
        clock += process.burst
        del remaining[process.pid]

    return _result(processes, schedule)


def srtf(jobs: Iterable[dict]) -> dict:
    """Shortest Remaining Time First: preempt when a shorter job is ready."""
    processes = _parse_processes(jobs)
    remaining = {p.pid: p.burst for p in processes}
    by_pid = {p.pid: p for p in processes}
    schedule = []
    clock = 0
    finished = set()
    final_time = max(p.arrival for p in processes) + sum(p.burst for p in processes)

    while len(finished) < len(processes):
        ready = [
            p for p in processes
            if p.pid not in finished and p.arrival <= clock and remaining[p.pid] > 0
        ]
        if not ready:
            next_arrival = min(p.arrival for p in processes if p.pid not in finished and p.arrival > clock)
            _append_segment(schedule, clock, next_arrival, "IDLE")
            clock = next_arrival
            continue

        process = min(ready, key=lambda p: (remaining[p.pid], p.arrival, p.pid))
        # Run until completion or the next arrival, then reconsider the ready set.
        future_arrivals = [p.arrival for p in processes if p.arrival > clock and p.pid not in finished]
        next_arrival = min(future_arrivals, default=final_time)
        run_until = min(clock + remaining[process.pid], next_arrival)
        _append_segment(schedule, clock, run_until, process.pid)
        remaining[process.pid] -= run_until - clock
        clock = run_until
        if remaining[process.pid] == 0:
            finished.add(process.pid)

    return _result(processes, schedule)


def format_gantt(result: dict) -> str:
    """Return a compact text timeline; a GUI can consume the raw schedule."""
    return " | ".join(
        f"{item['start']}--{item['end']}: {item['pid']}"
        for item in result["schedule"]
    )


if __name__ == "__main__":
    # Small example for exploring the output. Replace with data loaded from JSON/CSV.
    example = [
        {"pid": "P1", "arrival": 0, "burst": 7},
        {"pid": "P2", "arrival": 2, "burst": 4},
        {"pid": "P3", "arrival": 4, "burst": 1},
    ]
    for name, algorithm in (("FCFS", fcfs), ("SJF", sjf), ("SRTF", srtf)):
        result = algorithm(example)
        print(f"{name}: {format_gantt(result)}")
        print(
            f"  avg waiting={result['average_waiting']:.2f}, "
            f"avg turnaround={result['average_turnaround']:.2f}, "
            f"avg response={result['average_response']:.2f}"
        )
