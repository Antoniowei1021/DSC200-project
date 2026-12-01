# Measured scaling

100/500/1,000 rows are fixed-seed (200) subsamples without replacement; 2,690 is the real snapshot; 2x/5x/10x repeat its rows with unique synthetic IDs. One excluded warm-up per size, fresh worker per repeat. Input construction and imports excluded; filesystem caches may be warm. Total sums load, preparation, 3 grouped summaries, filtering and SQLite/JSON/CSV export; plotting and network are excluded. RSS is whole-worker high-water memory, not incremental allocation.

| Rows | Load (s) | Prepare (s) | Summarize (s) | Filter (s) | Export (s) | Total (s) | Peak RSS (MiB) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 0.0016 | 0.0098 | 0.0102 | 0.0006 | 0.0040 | 0.0260 | 68.6 |
| 500 | 0.0023 | 0.0095 | 0.0122 | 0.0006 | 0.0064 | 0.0310 | 70.7 |
| 1,000 | 0.0031 | 0.0101 | 0.0128 | 0.0006 | 0.0096 | 0.0363 | 75.6 |
| 2,690 | 0.0068 | 0.0138 | 0.0145 | 0.0007 | 0.0203 | 0.0562 | 87.8 |
| 5,380 | 0.0118 | 0.0166 | 0.0150 | 0.0008 | 0.0374 | 0.0821 | 105.7 |
| 13,450 | 0.0301 | 0.0283 | 0.0204 | 0.0011 | 0.0954 | 0.1741 | 149.9 |
| 26,900 | 0.0628 | 0.0475 | 0.0293 | 0.0017 | 0.1908 | 0.3331 | 229.3 |

All stated budgets met on this machine: **True**.

Raw repeats and min/max times: `benchmark.json`. Timings are machine dependent; repeated rows measure implementation scaling, not new housing-market evidence.
