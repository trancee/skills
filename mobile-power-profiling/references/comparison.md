# Controlled before/after comparison

The pairing and CSV rules here are this skill's conservative protocol, not a platform-provided significance test.

## Protocol

1. Change one thing between A and B. Fix the scenario, interval boundaries, repetition count, exclusion rules and cooldown before the first run.
2. Hold constant: physical device, OS, build mode, instruments, data and cache state, brightness, charging and pairing state, network type and signal, thermal state, and background apps.
3. Alternate the order (AB, BA, ...) so drift does not favour one variant. Start with at least three pairs and add more if noise dominates. No count guarantees significance.
4. Test small and large data, or Wi-Fi and cellular, as separate experiments. Do not average them.

## Reduce each run to one reading

- `energy_J = average_mW * duration_s / 1000` and `energy_mWh = average_mW * duration_s / 3600`, where the average is time-weighted. Apple impact scores cannot use these formulas.
- Do not bridge missing samples or counter resets. Exclude the run.
- If A and B finish in different times, compare energy for the same completed work and report the durations too. Do not trim the slower run to fit; the script requires equal durations.
- Keep the trace path and interval timestamps behind every value.

## Run the script

Copy `assets/readings.csv` (header only) and add real readings:

| Column | Contract |
|---|---|
| `pair` | Pair identifier with exactly one A and one B |
| `variant` | `A` baseline or `B` candidate |
| `device` | Same physical device on every row; do not publish serial numbers |
| `scenario` | Same scenario and interval definition |
| `metric` | Same lane, or same named set of non-overlapping rails |
| `unit` | `mW`, `J`, `mWh`, `battery_percent_per_hour` or `power_impact` |
| `duration_s` | Same positive duration on every row |
| `value` | Finite and non-negative |

```bash
python3 <skill-directory>/scripts/compare-runs.py readings.csv
```

The script rejects mixed contexts, duplicates, unmatched pairs and fewer than two pairs. Split mixed data into separate files instead of forcing it to pass.

It prints each delta (B − A), the means, the mean, median and range of the deltas, and `change_percent_of_baseline_mean = 100 * (Bmean / Amean - 1)`. A negative result means B was lower. If the baseline mean is zero the percentage is `null`. There is no confidence interval or pass/fail verdict.

## Conclude

Deltas with mixed signs mean you need more runs, not a claimed win. Check the other subsystems, duration and user-visible behaviour: less CPU can mean more network or GPU. State the exact metric, device and conditions. A rail or impact improvement does not predict a percentage gain in battery life.
