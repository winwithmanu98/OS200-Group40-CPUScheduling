# OS200-Group40-CPUScheduling
CPU scheduling simulator: FCFS, non-preemptive SJF, and preemptive SRTF.

## Module 1 owner
OBENG ERIC MANU: FCFS, SJF, SRTF, and their hand-worked unit tests.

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
