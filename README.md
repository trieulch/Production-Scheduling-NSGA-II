# Production Scheduling with NSGA-II

Scheduling 142 items through a 10-step cable assembly line, with two goals: finish sooner (makespan) and closer to each due date (TWET, total weighted earliness and tardiness).

**Full write-up:** https://trieulch.github.io/project-production-scheduling.html

## Run it

```
pip install -r requirements.txt
python nsga2_schedule.py
```

It takes well under a minute and prints the trade-off set, one schedule per line. Set `SEED_WITH_RULES = False` to start from random schedules, as in the original thesis.

## Results

| Method | TWET | Makespan (min) |
|---|---|---|
| Earliest due date first | 60,220 | 8,240 |
| NSGA-II, starting from simple rules (seed 1) | 48,903 to 52,892 | 8,240 to 8,359 |
| NSGA-II, random start (seeds 1 to 3) | 1.58M to 1.79M | 8,277 to 8,441 |

- Step 3 (fitting connectors) carries 8,136 of the 8,240 minutes, so it sets the pace of the whole line.
- A random start does not find the simple "most urgent first" order in 500 generations. Starting from simple rules fixes that.

## Files

- `nsga2_schedule.py`: the algorithm. It is a cleaned-up version of my 2023 graduation thesis code, with the rule-based start added.
- `JSP_dataset.xlsx`: processing times (minutes), priority weights and due dates. Order codes are replaced with item numbers.

## Assumptions

One machine per step, the same step order for every item, no setup time, no breakdowns, known processing times.
