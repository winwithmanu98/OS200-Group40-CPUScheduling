"""Run and compare the CPU scheduling algorithms with a Tkinter Gantt chart.
Module owner: OBENG ERIC MANU
"""

import json
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

from cpu_scheduling_module import fcfs, sjf, srtf
from module2_rr_priority import round_robin, priority_aging


DATA_DIR = Path(__file__).parent / "data"
ALGORITHMS = (("FCFS", fcfs), ("SJF", sjf), ("SRTF", srtf))


def load_case(path: Path) -> dict:
    """Load one JSON case and check its basic shape."""
    with path.open(encoding="utf-8-sig") as stream:
        case = json.load(stream)
    if not isinstance(case, dict) or not isinstance(case.get("processes"), list):
        raise ValueError("JSON must contain a 'processes' list")
    if not case["processes"]:
        raise ValueError("The processes list cannot be empty")
    for index, process in enumerate(case["processes"], start=1):
        if not all(key in process for key in ("pid", "arrival", "burst")):
            raise ValueError(f"Process {index} needs pid, arrival, and burst")
    return case


class SchedulerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("CPU Scheduling: FCFS, SJF, and SRTF")
        root.geometry("1050x620")
        root.minsize(760, 480)

        top = ttk.Frame(root, padding=10)
        top.pack(fill="x")
        ttk.Label(top, text="Input case:").pack(side="left")
        self.case_choice = tk.StringVar()
        self.case_box = ttk.Combobox(
            top, textvariable=self.case_choice, state="readonly", width=30,
            values=[p.name for p in sorted(DATA_DIR.glob("*.json"))],
        )
        self.case_box.pack(side="left", padx=8)
        self.case_box.current(0)
        ttk.Button(top, text="Run comparison", command=self.run_case).pack(side="left")
        ttk.Label(top, text="Quantum:").pack(side="left", padx=(12, 2))
        self.quantum_var = tk.StringVar(value="2")
        ttk.Entry(top, textvariable=self.quantum_var, width=4).pack(side="left")
        ttk.Label(top, text="Aging interval:").pack(side="left", padx=(12, 2))
        self.aging_var = tk.StringVar(value="5")
        ttk.Entry(top, textvariable=self.aging_var, width=4).pack(side="left")
        self.case_description = ttk.Label(root, padding=(12, 0))
        self.case_description.pack(anchor="w")

        self.chart = tk.Canvas(root, background="white", height=280, highlightthickness=1,
                               highlightbackground="#cccccc")
        self.chart.pack(fill="both", expand=True, padx=12, pady=10)
        self.chart.bind("<Configure>", lambda _event: self.run_case())

        self.table = ttk.Treeview(
            root, columns=("algorithm", "wait", "turnaround", "response"),
            show="headings", height=6,
        )
        for key, title, width in (
            ("algorithm", "Algorithm", 180), ("wait", "Average waiting", 200),
            ("turnaround", "Average turnaround", 220), ("response", "Average response", 200),
        ):
            self.table.heading(key, text=title)
            self.table.column(key, width=width, anchor="center")
        self.table.pack(fill="x", padx=12, pady=(0, 12))
        self.case_box.bind("<<ComboboxSelected>>", lambda _event: self.run_case())
        self.run_case()

    def run_case(self):
        if not self.case_choice.get():
            return
        try:
            case = load_case(DATA_DIR / self.case_choice.get())
            results = [(name, algorithm(case["processes"])) for name, algorithm in ALGORITHMS]
            quantum = int(self.quantum_var.get())
            aging = int(self.aging_var.get())
            results.append((f"Round Robin (q={quantum})", round_robin(case["processes"], quantum)))
            results.append((f"Priority + aging ({aging})", priority_aging(case["processes"], aging)))
        except (OSError, json.JSONDecodeError, ValueError, KeyError) as error:
            messagebox.showerror("Could not run case", str(error))
            return

        self.case_description.config(
            text=f"{case.get('case_name', self.case_choice.get())}: {case.get('description', '')}"
        )
        self.draw_schedules(results)
        for row in self.table.get_children():
            self.table.delete(row)
        for name, result in results:
            self.table.insert("", "end", values=(
                name, f"{result['average_waiting']:.2f}",
                f"{result['average_turnaround']:.2f}",
                f"{result['average_response']:.2f}",
            ))
        self.print_results(case, results)

    def draw_schedules(self, results):
        canvas = self.chart
        canvas.delete("all")
        width = max(canvas.winfo_width(), 500)
        left, right = 95, width - 25
        top, row_height = 35, 65
        segments = [s for _, result in results for s in result["schedule"]]
        max_time = max((s["end"] for s in segments), default=1) or 1
        scale = (right - left) / max_time
        canvas.create_text(left, 15, text="Gantt chart (time units)", anchor="w", font=("Segoe UI", 10, "bold"))
        colors = {"IDLE": "#d9d9d9"}
        palette = ("#8ecae6", "#ffb703", "#90be6d", "#f4a261", "#cdb4db", "#f28482")
        pids = sorted({s["pid"] for s in segments if s["pid"] != "IDLE"})
        colors.update({pid: palette[i % len(palette)] for i, pid in enumerate(pids)})

        for row, (name, result) in enumerate(results):
            y = top + row * row_height
            canvas.create_text(left - 10, y + 18, text=name, anchor="e", font=("Segoe UI", 10, "bold"))
            for segment in result["schedule"]:
                x1 = left + segment["start"] * scale
                x2 = left + segment["end"] * scale
                canvas.create_rectangle(x1, y, x2, y + 36, fill=colors[segment["pid"]], outline="#333333")
                label = segment["pid"]
                if x2 - x1 > 30:
                    canvas.create_text((x1 + x2) / 2, y + 18, text=label, font=("Segoe UI", 9))
                canvas.create_text(x1, y + 48, text=str(segment["start"]), anchor="n", font=("Segoe UI", 8))
            final_end = result["schedule"][-1]["end"]
            canvas.create_text(left + final_end * scale, y + 48, text=str(final_end), anchor="n", font=("Segoe UI", 8))

    @staticmethod
    def print_results(case, results):
        print(f"\nInput case: {case.get('case_name', 'unnamed')}")
        print("Algorithm | Gantt schedule | Avg waiting | Avg turnaround | Avg response")
        for name, result in results:
            timeline = " ".join(
                f"{s['start']}-{s['end']}:{s['pid']}" for s in result["schedule"]
            )
            print(
                f"{name:9} | {timeline} | {result['average_waiting']:.2f} | "
                f"{result['average_turnaround']:.2f} | {result['average_response']:.2f}"
            )


if __name__ == "__main__":
    app_root = tk.Tk()
    SchedulerApp(app_root)
    app_root.mainloop()
