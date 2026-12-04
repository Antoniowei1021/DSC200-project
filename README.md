# DSC200-project

Rental price analysis near UC San Diego for DSC 200.

## Final M3 package

- [Final report (PDF)](docs/Final_Report.pdf) and [editable source](docs/final_report.md).
- [Acceptance criteria and scope changes](docs/m3_acceptance.md).
- [Measured scaling](results/m3/scaling/benchmark.md) and [performance budget](docs/performance_budget.md).
- [AI assistance and error/verification log](docs/agent_use_log.md).
- [GitHub Actions validation](https://github.com/Antoniowei1021/DSC200-project/actions/workflows/ci.yml).

### Reproduce from a clean checkout

Use Python 3.12 and Node.js 22 (Node is only needed for website/Python parity checks).

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python scripts/run_member_a.py
PYTHONPATH=src python -m unittest discover -s tests -v
python scripts/verify_m3.py
python scripts/benchmark_scaling.py
python scripts/build_final_report.py
```

On Windows PowerShell, activate `.venv\Scripts\Activate.ps1` and set
`$env:PYTHONPATH="src"` before running unittest. The benchmark uses Unix process
RSS and is supported on macOS/Linux; the GitHub Actions Ubuntu job runs it for
other platforms. Dependencies are pinned in `requirements-lock.txt`; no API key
is needed. Installation requires network access, subsequent analysis is offline.

The M3 verifier rebuilds in temporary directories and saves evidence to
`results/m3/validation/`. It checks repeated results, source preservation, fresh
figures, and nine website/Python filtering scenarios. CI performs the same checks
and uploads its own evidence instead of replacing committed local measurements.

The final report is checked against the repository requirements and the shared
M2 document. The exact Gradescope upload is not available here; see the evidence
boundary in `docs/m3_acceptance.md`. Submit the PDF and repository link through
the course submission system.

## Frozen dataset

Use the committed snapshot for project analysis; an API key is **not required**.

| Item | Value |
| --- | --- |
| Source | RentCast rental listings API |
| Collection window | November 16, 2026, 10:21:39-10:23:19 America/Los_Angeles (UTC-08:00) |
| Campus reference | Latitude 32.8801, longitude -117.2340 |
| Search | 10-mile straight-line radius, `status=Active` |
| Frozen records | 2,690 unique IDs and formatted addresses |
| Missing floor area | 85 records; retained without imputation |
| Missing rent, bedrooms, bathrooms, coordinates | 0 records |
| API requests | 6 pages plus 1 overlapping boundary-repair request |

Snapshot: [`data/frozen/ucsd_rentals_2026-11-16_102139_PT/`](data/frozen/ucsd_rentals_2026-11-16_102139_PT/).

- `rentals.sqlite`: SQLite database with `listings`, `raw_listings`, and `snapshot_metadata` tables.
- `listings.json`: analysis fields, derived distance and rent per square foot, and source-page provenance.
- `raw_listings.json` and `pages/`: complete provider records and original API responses.
- `schema.json`, `quality_report.json`, and `manifest.json`: field definitions, quality checks, and collection provenance.
- `SHA256SUMS`: checksums for every snapshot file except the checksum list itself.

The snapshot is committed byte-for-byte as collected and finalized. Its original collection notes are preserved; this repository intentionally tracks that one frozen version. Write cleaned datasets and analysis outputs elsewhere. Git does not preserve read-only file permissions, so use the checksums and read-only database access to protect the baseline.

## Verify and read the data

Python 3.9 or later is sufficient for the collection and snapshot-verification scripts; they use the standard library. The analysis below has additional dependencies.

From the repository root, verify the checksums, database integrity, record count, and geographic bounds:

```bash
python3 scripts/verify_snapshot.py
```

Read the database without allowing modifications:

```python
from pathlib import Path
import sqlite3

path = Path("data/frozen/ucsd_rentals_2026-11-16_102139_PT/rentals.sqlite").resolve()
with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as connection:
    rows = connection.execute(
        "SELECT id, price, bedrooms, bathrooms, squareFootage, distanceToCampusMiles "
        "FROM listings"
    ).fetchall()
```

## Member A: offline preparation and initial analysis

Tested with Python 3.12. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-analysis.txt
python scripts/run_member_a.py
PYTHONPATH=src python -m unittest tests.test_member_a -v
python scripts/verify_member_a.py
```

No API key or new collection is needed. The analysis verifies the frozen snapshot, adds analysis columns and review flags without deleting rows, and writes:

- `data/processed/member_a/analysis.sqlite`: regenerated `analysis_listings` table, one row per original listing ID.
- `data/processed/member_a/analysis_listings.json`: the same derived records, with missing values as JSON null.
- [`results/member_a/`](results/member_a/): descriptive tables, figures, summary and execution provenance.
- [`docs/member_a_handoff.md`](docs/member_a_handoff.md): data model, rules, findings, report-ready wording, tests and team handoff.
- [`docs/member_A_data_models_assumptions.md`](docs/member_A_data_models_assumptions.md): report-ready Sections 3 (Data Models) and 4 (Assumptions & Constraints).
- [`docs/Member_A_M2_Handoff.pdf`](docs/Member_A_M2_Handoff.pdf): four-page shareable contribution package. To rebuild it, install `requirements-documents.txt` and run `python scripts/build_member_a_pdf.py` after the analysis and verification commands.

Derived databases are ignored by Git and can be recreated from the committed snapshot. The primary analysis retains all 2,690 listings. Only 2,605 have valid area for price-per-square-foot statistics. All unusual observations are retained with flags. Values are advertised listing prices; the room-versus-entire-unit basis has not been verified.

Member B's filtering MVP is implemented in `src/ucsd_rentals/filtering.py` and `scripts/filter_listings.py`; see [README_MVP.md](README_MVP.md). Requirements and three UML diagrams are in `docs/`, and the test suite includes Member C's functional tests.

## Project website

The [UCSD Rental Atlas website](website/README.md) presents the frozen dataset,
bedroom and distance comparisons, and interactive filters with CSV export.
The page contains 2,690 records from the same snapshot; it does not call RentCast.

```bash
python3 website/build_data.py
python3 -m http.server 8765 --directory website/dist
```

Open http://localhost:8765. The self-contained `website/dist/` folder can be
served by a static host. AI assisted the website implementation and validation.

## Collection and completeness

The initial six pages returned 2,690 rows but only 2,689 unique IDs. A tied `lastSeenDate` across the offset-1,000 boundary caused one duplicate and one missing listing. An overlapping request at offset 990 with limit 20 recovered the missing listing. Duplicate records were checked for identical contents before deduplication. The final 2,690 unique records match the total reported by all seven responses.

All unique records were retained, including missing areas and unusual prices. Different apartments in one building may share coordinates and are not necessarily independent statistical observations.

This is the complete **RentCast query result during the recorded collection window**, not all rental listings in the market or an atomic provider snapshot. `Active` and `lastSeenDate` are provider assertions. Advertised rents have not been adjusted for fees, lease terms, furniture, concessions, or room-versus-entire-unit differences.

## Collecting a new version (optional)

The project should use the existing frozen data. Only run collection when intentionally requesting a new version and after checking the account's API allowance. Set `RENTCAST_API_KEY` in your local process environment; never put a real key in source code, commits, issues, or notebooks.

```bash
python3 scripts/freeze_rentcast.py
```

The collector creates a new timestamped directory, saves each page, and stops if completeness checks fail. It never overwrites the committed snapshot and makes no automatic retries. If a boundary problem is found, inspect the saved pages before using `repair_rentcast_page.py` with a targeted offset and limit, then run `finalize_rentcast_pages.py` on that new directory. The finalizer is preserved from this collection and its narrative describes the specific November 16 repair; adapt that narrative before using it for a different collection.

## Data rights and AI assistance

The dataset is third-party RentCast API data, not data owned or relicensed as open source by this project. See [DATA_LICENSE.txt](DATA_LICENSE.txt) and the [RentCast API terms](https://www.rentcast.io/terms-api).

AI assistance was used for source research, collection scripts, pagination diagnosis, dataset validation, Member A's data preparation and analysis code, test fixtures, figures, and documentation. These contributions are recorded here for course transparency. Team members should review the code and results and follow the course's full AI disclosure requirements. The required personal reflection is not included here and must be written by the students themselves.
