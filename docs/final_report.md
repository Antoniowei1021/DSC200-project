# UCSD Rental Atlas

**M3 Final Report | December 4, 2026**  
Shuang Liang, Eric Wei, Steve Zhao | DSC 200, UC San Diego  
Repository: [github.com/Antoniowei1021/DSC200-project](https://github.com/Antoniowei1021/DSC200-project)

## Problem, users and delivered system

Students comparing rentals near UC San Diego need to distinguish differences in advertised price, bedroom count and location. We built an offline, reproducible analysis pipeline and a project website that summarizes a fixed rental snapshot. Users filter by monthly budget, bedrooms and straight-line distance, inspect addresses on a zoomable map, and export CSV. A chosen resident count adds an equal-split rent estimate and per-person cap, without verifying occupancy. Filters update the map, table, count, medians and export; overview charts describe the full snapshot. The system does not predict prices, verify current availability or estimate commute time.

## Data and processing decisions

The source is the RentCast long-term rental listings API, captured on November 16, 2026, from 10:21:39 to 10:23:19 Pacific. The query requested Active listings within 10 miles of the UCSD reference point (32.8801, -117.2340). Six initial pages contained 2,690 rows but only 2,689 unique IDs; an overlapping boundary request recovered the missing record. The finalized dataset has 2,690 unique provider IDs, with raw responses, collection manifests, an SQLite database and SHA-256 checksums retained for provenance.

Preparation preserves every original row and field. Numeric validation and distance calculation add analysis columns; suspicious values receive review flags rather than automatic deletion. All 2,690 listings contribute to monthly-rent analysis. Floor area is missing for 85 listings, so rent-per-square-foot analysis uses 2,605; missing areas are not imputed. A frozen baseline makes team results reproducible without further API cost, at the expense of freshness. RentCast and third-party data rights remain applicable; the project does not relicense the source data as open data.

## Results and evidence of correctness

The median advertised monthly rent is **$3,295**. By bedroom count, the medians are **$2,250.50** for studios (n=144), **$2,753** for one-bedroom listings (n=950), and **$3,581** for two-bedroom listings (n=1,105). Within one-bedroom listings, the 0-1 mile median is $3,317.50 (n=10), compared with $2,700 at 5-10 miles (n=694). Unequal sample sizes and unmeasured property differences limit interpretation; these contrasts are not causal estimates. The website adds geographic views to the bedroom and distance figures.

All **26 Python tests and 8 browser-logic tests** passed locally. They include hand-calculable summary statistics, inclusive filter boundaries, studio/empty results, invalid numbers, missing/duplicate IDs, corrupt or unreadable databases, raw-column preservation, shared-rent arithmetic, coordinate grouping and CSV output. An independent SQL query verifies that one bedroom, rent at most $3,000 and distance at most 3 miles yields **108 listings**, with median rent **$2,500**. The M3 verifier also passed **23 acceptance checks**: two fresh builds have identical numerical and processed outputs, all frozen-file hashes remain unchanged, and nine browser/Python filter scenarios agree. Fresh figures are generated during verification; manual review complements automated artifact checks. GitHub Actions reruns the tests, reconstruction, scaling and report build on Linux and retains evidence artifacts.

<!-- pagebreak -->

## Measured scaling and performance budget

The local Python 3.12.14 benchmark ran on macOS/arm64 (10 logical CPUs). It measures loading, preparation, three grouped summaries, filtering, and SQLite/JSON/CSV export. Each size uses five timed fresh processes after one excluded warm-up. The 100-, 500- and 1,000-row inputs are fixed-seed real subsamples; 2,690 is the full snapshot; larger inputs replicate its rows with synthetic unique IDs. Imports, input construction, plotting, browser maps and network are excluded; filesystem caches may be warm. Selected median times and maximum process RSS follow; all seven sizes and raw repetitions are committed.

| Records | Total seconds | Filter seconds | Peak RSS (MiB) | Input |
|---:|---:|---:|---:|---|
| 100 | 0.0260 | 0.0006 | 68.6 | Real subsample |
| 500 | 0.0310 | 0.0006 | 70.7 | Real subsample |
| 1,000 | 0.0363 | 0.0006 | 75.6 | Real subsample |
| 2,690 | 0.0562 | 0.0007 | 87.8 | Original snapshot |
| 26,900 | 0.3331 | 0.0017 | 229.3 | 10x synthetic |

The reviewed M2 requirements had no numeric performance budget. Before these M3 measurements, we set targets of under 5 seconds for baseline processing, under 0.1 seconds for baseline filtering, and under 15 seconds / 512 MiB at 10x. **All four targets were met locally.** At 10x, export was the largest measured stage (0.191 seconds). Time grew 5.9x and peak RSS 2.6x for 10x more rows. Small inputs show fixed preparation/grouping overhead. These measurements are not proof of asymptotic complexity: scans/filtering are approximately linear; quantiles, ordering and indexes may require sorting. Larger workloads could use chunked export or indexed queries. CI retains separate machine-dependent results.

## Scope changes, trade-offs and reproducibility

The early introduction named Zillow, Apartments.com and Census; the shared M2 document already specifies RentCast. M3 retains that source and adds the website, map and shared-rent scenarios. Amenities and real-time availability remain outside scope. Location uses provider addresses, coordinates, ZIP and straight-line distance; verified community names are unavailable. The website is an added presentation interface over the same frozen data. These changes and every available M2 acceptance criterion are mapped to implementation and evidence in `docs/m3_acceptance.md`. Python 3.12 and direct/transitive package versions are pinned; the README gives installation, analysis, testing, website and report commands. The pipeline uses functions/modules rather than one monolithic notebook.

## AI assistance, limitations and completion

An OpenAI coding assistant helped with collection, analysis, tests, documentation, the website, M3 automation and this report. One concrete failure was the initial pagination strategy: raw row count matched the API total, but unique-ID validation exposed one duplicate and one missing listing. The incomplete manifest was preserved, and an overlapping request repaired the boundary. A stale AI-assisted README also incorrectly said filtering was unimplemented; a code/test audit corrected it. The detailed log in `docs/agent_use_log.md` records detection and verification rather than treating generated output as authoritative.

The data are provider-listed asking rents, not verified leases or complete market coverage. Rooms, floorplans and entire units are not independently distinguished; fees and concessions are not normalized. Shared coordinates can make observations dependent. The project is complete for the documented descriptive-analysis and filtering scope because inputs are traceable, outputs are reproducible, acceptance checks pass and measured performance meets the stated targets. Acceptance evidence is mapped to the repository requirements and shared M2 document. The AI-use log distinguishes verified assistance from teammate details still requiring confirmation.
