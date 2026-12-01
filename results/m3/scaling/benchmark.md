# Measured scaling

1x is the real snapshot; 2x/5x/10x repeat its rows with unique synthetic IDs. One excluded warm-up per size, fresh worker per repeat. Input construction and imports excluded; filesystem caches may be warm. Total sums load, preparation, 3 grouped summaries, filtering and SQLite/JSON/CSV export; plotting and network are excluded. RSS is whole-worker high-water memory, not incremental allocation.

| Rows | Load (s) | Prepare (s) | Summarize (s) | Filter (s) | Export (s) | Total (s) | Peak RSS (MiB) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2,690 | 0.0074 | 0.0150 | 0.0155 | 0.0008 | 0.0216 | 0.0599 | 87.5 |
| 5,380 | 0.0130 | 0.0190 | 0.0168 | 0.0010 | 0.0405 | 0.0894 | 107.8 |
| 13,450 | 0.0329 | 0.0315 | 0.0234 | 0.0013 | 0.0999 | 0.1937 | 150.8 |
| 26,900 | 0.0642 | 0.0488 | 0.0300 | 0.0018 | 0.1936 | 0.3389 | 225.7 |

All stated budgets met on this machine: **True**.

Raw repeats and min/max times: `benchmark.json`. Timings are machine dependent; repeated rows measure implementation scaling, not new housing-market evidence.
