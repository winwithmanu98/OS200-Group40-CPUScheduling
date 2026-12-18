# OS200-Group40-CPUScheduling
CPU scheduling simulator: FCFS, non-preemptive SJF, and preemptive SRTF.

## Module 1 owner
OBENG ERIC MANU: FCFS, SJF, SRTF, and their hand-worked unit tests.

## Module 2 owner
ACHEAMPONG OKYERE EMMANUEL: Round Robin (settable quantum), Priority with aging, and their hand-worked unit tests.

## Run
Use Python 3. Open a terminal in this folder and run:

```text
python run_scheduler.py
```

Choose an input case from the menu. The app compares all three algorithms on that same process list, shows their Gantt charts and average waiting, turnaround, and response times. The same comparison is also printed in the terminal.

## Input files
JSON cases are in `data/`. Each file has a `processes` list. Every process uses:

- `pid`: process ID
- `arrival`: arrival time (non-negative integer)
- `burst`: CPU burst length (positive integer)

The three supplied cases include a standard example, varied arrivals, and an edge case with idle gaps and tied burst lengths.

## Run the tests
```text
python -m unittest discover -s tests
```

AI assistance was used to draft and explain parts of the scheduling implementation and test scaffolding. The module owner reviewed the output and should be able to explain and adapt each part during the presentation.


## Module 2: Round Robin and Priority with aging
Files: `module2_rr_priority.py`, `test_module2_rr_priority.py`, and the data files `module2_basic.json`, `module2_aging.json` and `module2_edge_case.json`.

In the window, change the **Quantum** box (Round Robin) or the **Aging interval** box (Priority), then click **Run comparison**. A lower priority number means a higher priority. An aging interval of 0 turns aging off.

Run the Module 2 tests:

```text
python -m unittest test_module2_rr_priority -v
```

AI assistance (Claude) was used to help write and explain the Module 2 code, tests and data files. The module owner ran the tests and the simulator.