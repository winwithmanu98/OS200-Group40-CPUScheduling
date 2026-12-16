# Module 3: MLFQ and Context-Switch Cost
# Owner: NORVINYO DELALI EBENEZER
from collections import deque
from cpu_scheduling_module import Process, Segment


def calc_times(arrival: int, burst: int, completion: int) -> tuple[int, int]:
    turnaround = completion - arrival
    waiting = turnaround - burst
    return turnaround, waiting


def context_switch_delay(current_pid: str | None, next_pid: str, cs_cost: int) -> int:
    if cs_cost <= 0:
        return 0
    if current_pid is not None and current_pid != next_pid:
        return cs_cost
    return 0


def run_one_step(remaining: int, quantum: int, time: int) -> tuple[int, int, int]:
    ran = min(quantum, remaining)
    new_time = time + ran
    new_remaining = remaining - ran
    return new_time, new_remaining, ran


def schedule_mlfq_simple(
    processes: list[Process],
    quanta: list[int] | None = None,
    cs_cost: int = 1,
) -> tuple[list[Segment], list[dict]]:
    if not quanta:
        quanta = [2, 4, 8]

    ordered = sorted(processes, key=lambda p: (p.arrival, p.pid))
    remaining = {p.pid: p.burst for p in ordered}
    completion: dict[str, int] = {}

    queues: list[deque[Process]] = [deque() for _ in quanta]
    segments: list[Segment] = []

    time = 0
    idx = 0
    current_pid: str | None = None

    def add_arrivals(now: int) -> None:
        nonlocal idx
        while idx < len(ordered) and ordered[idx].arrival <= now:
            queues[0].append(ordered[idx])
            idx += 1

    add_arrivals(0)

    while len(completion) < len(ordered):
        active_idx = next((i for i, q in enumerate(queues) if q), None)
        if active_idx is None:
            if idx < len(ordered):
                next_t = ordered[idx].arrival
                segments.append(Segment(start=time, end=next_t, pid="IDLE"))
                time = next_t
                current_pid = None
                add_arrivals(time)
                continue
            break

        proc = queues[active_idx].popleft()
        quantum = quanta[active_idx]
        next_idx = min(active_idx + 1, len(queues) - 1)

        delay = context_switch_delay(current_pid, proc.pid, cs_cost)
        if delay > 0:
            segments.append(Segment(start=time, end=time + delay, pid="CS"))
            time += delay
            add_arrivals(time)

        start_t = time
        time, remaining[proc.pid], _ = run_one_step(remaining[proc.pid], quantum, time)
        segments.append(Segment(start=start_t, end=time, pid=proc.pid))
        current_pid = proc.pid

        add_arrivals(time)

        if remaining[proc.pid] == 0:
            completion[proc.pid] = time
        else:
            queues[next_idx].append(proc)

    rows = []
    for p in ordered:
        tat, wt = calc_times(p.arrival, p.burst, completion[p.pid])
        rows.append(
            {
                "pid": p.pid,
                "arrival": p.arrival,
                "burst": p.burst,
                "completion": completion[p.pid],
                "turnaround": tat,
                "waiting": wt,
            }
        )

    return segments, rows


def summarize_mlfq(rows: list[dict], segments: list[Segment]) -> dict[str, float | int]:
    count = len(rows)
    avg_tat = sum(r["turnaround"] for r in rows) / count if count else 0.0
    avg_wt = sum(r["waiting"] for r in rows) / count if count else 0.0
    cs_count = sum(1 for s in segments if s.pid == "CS")
    return {
        "avg_turnaround": round(avg_tat, 2),
        "avg_waiting": round(avg_wt, 2),
        "context_switches": cs_count,
    }


if __name__ == "__main__":
    sample = [
        Process("P1", 0, 5),
        Process("P2", 1, 3),
    ]
    segs, table = schedule_mlfq_simple(sample, quanta=[2, 4, 8], cs_cost=1)
    for s in segs:
        print(f"[{s.start}..{s.end}] {s.pid}")
    for r in table:
        print(r)
    print("Summary:", summarize_mlfq(table, segs))