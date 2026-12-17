# Module 2: Round Robin and Priority with aging
# Owner: Acheampong Okyere Emmanuel


from collections import deque

from cpu_scheduling_module import (
    _append_segment,
    _parse_processes,
    _result,
    format_gantt,
)


def round_robin(jobs, quantum=2):
    """Round Robin. New arrivals join the queue before a preempted process."""
    if quantum <= 0:
        raise ValueError("Quantum must be positive")
    processes = _parse_processes(jobs)
    order = sorted(processes, key=lambda p: (p.arrival, p.pid))
    remaining = {p.pid: p.burst for p in processes}
    schedule, queue = [], deque()
    time, next_index, done = 0, 0, 0

    while done < len(order):
        while next_index < len(order) and order[next_index].arrival <= time:
            queue.append(order[next_index])
            next_index += 1
        if not queue:
            next_arrival = order[next_index].arrival
            _append_segment(schedule, time, next_arrival, "IDLE")
            time = next_arrival
            continue
        process = queue.popleft()
        run = min(quantum, remaining[process.pid])
        _append_segment(schedule, time, time + run, process.pid)
        time += run
        remaining[process.pid] -= run
        while next_index < len(order) and order[next_index].arrival <= time:
            queue.append(order[next_index])
            next_index += 1
        if remaining[process.pid] > 0:
            queue.append(process)
        else:
            done += 1
    return _result(processes, schedule)


def priority_aging(jobs, aging_interval=5):
    """Non-preemptive priority. Lower number = higher priority.
    Every aging_interval units a process waits, its priority number drops by 1.
    aging_interval=0 turns aging off."""
    jobs = list(jobs)
    processes = _parse_processes(jobs)
    priority = {str(j["pid"]): int(j.get("priority", 0)) for j in jobs}
    pending = sorted(processes, key=lambda p: (p.arrival, p.pid))
    schedule, time = [], 0

    while pending:
        ready = [p for p in pending if p.arrival <= time]
        if not ready:
            next_arrival = min(p.arrival for p in pending)
            _append_segment(schedule, time, next_arrival, "IDLE")
            time = next_arrival
            continue

        def effective(p):
            boost = (time - p.arrival) // aging_interval if aging_interval > 0 else 0
            return max(0, priority[p.pid] - boost)

        chosen = min(ready, key=lambda p: (effective(p), p.arrival, p.pid))
        _append_segment(schedule, time, time + chosen.burst, chosen.pid)
        time += chosen.burst
        pending.remove(chosen)
    return _result(processes, schedule)


if __name__ == "__main__":
    example = [
        {"pid": "P1", "arrival": 0, "burst": 7, "priority": 3},
        {"pid": "P2", "arrival": 2, "burst": 4, "priority": 1},
        {"pid": "P3", "arrival": 4, "burst": 1, "priority": 2},
    ]
    for name, result in (
        ("Round Robin (q=2)", round_robin(example, 2)),
        ("Priority + aging", priority_aging(example, 5)),
    ):
        print(f"{name}: {format_gantt(result)}")
        print(
            f"  avg waiting={result['average_waiting']:.2f}, "
            f"avg turnaround={result['average_turnaround']:.2f}, "
            f"avg response={result['average_response']:.2f}"
        )