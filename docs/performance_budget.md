# Performance budget and measurement contract

Defined during M3 finalization on November 30, 2026, before the benchmark run.
The repository M2 requirements had no numeric runtime or memory target. This
is an explicitly documented scope clarification, not a claim about an earlier
performance commitment.

On the documented local Python 3.12 environment:

- At 2,690 records, measured pipeline stages should total under 5 seconds.
- At 2,690 records, an in-memory combined filter should take under 0.1 seconds.
- At 26,900 records (10x synthetic stress data), measured stages should total
  under 15 seconds and the fresh worker's peak RSS should stay below 512 MiB.

Run `python scripts/benchmark_scaling.py`. Five timed repetitions per size
follow one excluded warm-up; each repetition runs in a fresh worker process.
Measure loading, preparation, three grouped summaries, filtering and export.
The total excludes imports, input generation, chart rendering and API calls;
those exclusions are explicit, so it is not full CLI startup latency.

The 100-, 500- and 1,000-row inputs are real subsamples drawn without replacement
using random seed 200. They measure small-input overhead, not new market evidence.
The baseline is the actual frozen database. Larger inputs repeat the observed
rows with distinct synthetic IDs; they preserve the distributions and missing
values but do not represent additional independent listings. Memory is total
worker high-water RSS. Timing varies by machine and filesystem caches.
CI records its own three-repeat benchmark as a downloadable artifact; noisy
shared-runner timing is reported rather than used as a hard correctness gate.

Expected cost: numeric conversion, distance calculations and Boolean filtering
scan rows, approximately O(n). Grouping uses hashes; medians/quantiles can require
ordering within groups. SQLite ordering/index creation and sorting can be
O(n log n). Prepared DataFrames and exports occupy O(n) memory, with additional
copies. A 10x timing ratio is empirical evidence, not proof of asymptotic cost.

These are offline pipeline measurements. They do not measure interactive map
rendering, OpenStreetMap tile delivery or concurrent web users. Replication is
valid for measuring implementation cost, not for increasing the market sample
size or establishing accuracy on new housing observations.
