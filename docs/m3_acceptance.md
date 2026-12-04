# M3 acceptance evidence and scope changes

Baseline: `docs/member_B_requirements.md`, `docs/member_C_Introduction.md`, and
the [shared M2 project update](https://docs.google.com/document/d/1yOeI1YR6XfnV4kS1jKL_88_pcYkUbKdu9lHa3w7GS6U/edit),
reviewed on December 4, 2026. The shared document explicitly selects FR-01 to
FR-03 and NFR-01 to NFR-03 for grading; the criteria below cover those requirements.
The exact Gradescope-uploaded PDF is unavailable, so this does not attest that
the shared document is byte-identical to the submitted file.

## Functional requirements

| Criterion | Implementation and evidence |
|---|---|
| FR-01 AC-1: read-only source and ID preservation | `load_snapshot`; M3 verifier compares all 20 raw columns in fresh SQLite output against the original and checks 2,690 unique IDs. |
| FR-01 AC-2: reject missing or duplicate IDs | `test_source_rejects_missing_and_duplicate_ids`; invalid inputs fail without modifying the test database. |
| FR-01 AC-3: retain eligible incomplete records | FT-01 and `missing_area_denominators`: all 85 missing-area records remain in monthly-rent analysis. |
| FR-02 AC-1: optional combined filters | Original filtering tests cover omitted filters and AND semantics. Independent SQL and nine website/Python comparisons verify real records. |
| FR-02 AC-2: inclusive bounds, exact bedrooms | Boundary fixture includes rent exactly $2,500 and distance exactly 5 miles; studio is 0; distance omission preserves the 10-mile universe. |
| FR-02 AC-3: invalid input errors | Original tests reject strings, booleans, negative numbers, NaN, infinity and fractional bedrooms in the Python API; argparse converts CLI text to numeric input. |
| FR-03 AC-1: count, mean, median, quartiles, min/max | `test_all_summary_statistics_against_known_fixture` checks all values independently. Rebuilt tables match across runs; the overall median is independently recomputed with `statistics.median`. |
| FR-03 AC-2: labeled bedroom visualizations | Fresh PNG/PDF bedroom and distance figures generated in the M3 verifier. Website adds relative geographic locations. Original figures include units and group sample sizes; visual review complements file checks. |
| FR-03 AC-3: area-specific denominators | 2,690 monthly-rent records; 2,605 area-valid; 85 excluded only from rent-per-area; no imputation. |

## Non-functional requirements

| Criterion | Implementation and evidence |
|---|---|
| NFR-01 AC-1: consistent results | Two fresh pipeline builds give identical numerical tables and processed JSON; nine web/Python filter cases agree. Runtime timestamps and PDF metadata are not expected to be byte-identical. |
| NFR-01 AC-2: offline reproduction | Frozen inputs committed; analysis and tests need no RentCast key. Python 3.12 and direct/transitive packages are pinned in `requirements-lock.txt`; dependency installation itself requires network access. |
| NFR-02 AC-1: preserve source hashes | All frozen file hashes compared before and after both builds; baseline checksums and SQLite integrity also verified. |
| NFR-02 AC-2: separate outputs | Derived data go to `data/processed/` or temporary directories; scripts reject destinations inside the frozen directory. |
| NFR-03 AC-1: predictable invalid input errors | `test_invalid_filter_parameters_raise_clear_errors` plus existing CLI failure/empty-result tests. |
| NFR-03 AC-2: stop on inaccessible/corrupt data | Missing-source FT-03; M3 corrupt-database and filesystem-permission-denied subcases; checksum validation before analysis. No new frozen database is silently created. |

The current suite has 26 Python unit/functional test methods and 8 Node.js
browser-logic scenarios. The M3 verifier performs 23 additional
reproducibility/acceptance checks. These counts describe different
levels of testing; neither is a claim of complete coverage. There are no external
data joins; preservation of IDs and raw columns checks that transformation does
not introduce row loss or many-to-many expansion.

## Changes and clarifications since M2

- The early introduction listed Zillow, Apartments.com and Census as candidate
  sources. The implemented source is RentCast only, chosen for accessible bulk
  retrieval within the collection budget. No amenities analysis is claimed.
- Location means straight-line distance from a fixed UCSD reference and ZIP
  code, not a verified neighborhood or transit route. No commute-time or causal
  inference is claimed.
- The introduction's three-visualization goal is satisfied by bedroom rent,
  distance-band rent, and the website's relative-location graphic. The website
  is an added demonstration interface over the existing offline analysis.
- Filters narrow the result set; adding filters does not make data more accurate.
  All conditions combine with AND. The plots show full-snapshot summaries; the
  filter controls update the result table/count/median, interactive map and CSV,
  not those plots.
- A numerical performance budget was added at M3 finalization because the
  repository M2 specification contained none. See `performance_budget.md` and
  the actual timing distributions in `results/m3/scaling/benchmark.json`.
- The historical three FT cases remain intact. FR-02 coverage was added by
  Member B and is now correctly referenced in `functional_test_cases.md`.

## M3 submission package

Submit the repository link and the team-reviewed report PDF on Gradescope.
`Final_Report.pdf` is the finalized report artifact; generating or committing it
does not submit it to Gradescope. CI is in `.github/workflows/ci.yml`; each run uploads its own
validation, scaling and report artifacts. Committed evidence is from the local
run; the Actions page records the independent Linux run and its exact commit.

Individual interviews and peer evaluations are separate student responsibilities.

## Map and shared-rent extension: November 30

- Positive integer resident assumptions add equal-split estimates and an optional
  per-person cap. Original monthly rent remains unchanged. Tests check invalid
  counts, exact boundaries, rounding, combined caps and nonmutation.
- Website scenarios check shared-coordinate grouping, invalid coordinates and
  all-match CSV exports with escaped addresses and resident assumptions. The real
  two-resident / $1,500-per-person / one-bedroom / 3-mile scenario returns 108
  rows; Python/browser parity independently checks this against SQL-backed data.
- The map displays 2,690 rows at 1,326 distinct coordinates, with zoom, pan, price
  display switching and table-to-map navigation. Addresses come from the provider;
  verified community names and occupancy limits are unavailable.
- Manual browser review covers filtering, table-to-map popups, zoom, price mode
  switching, and a 390-pixel mobile layout. This complements the automated logic
  tests; it is not an automated end-to-end map test.
- Leaflet is local; OpenStreetMap tiles require network access. Offline numerical
  reproduction remains supported. Pipeline scaling measurements do not measure
  browser map rendering, tile throughput or concurrent-user load.

## December 4 review against the shared M2 document

- The shared M2 introduction already specifies RentCast. Zillow, Apartments.com
  and Census were earlier candidate sources, not an unfulfilled M2 collection
  requirement. Its functional and non-functional criteria match the mapping above.
- Real-data filtering is checked against independent SQL (108 matches), and all
  nine Python/website scenarios agree. The bedroom/distance figures and geographic
  visualizations fulfill the three-visualization target. ZIP and unit-size
  comparisons are retained in `results/member_a/rent_by_zip.json` and the bedroom/
  rent-per-square-foot summaries; no longitudinal trend inference is claimed.
- Local reconstruction and Linux CI provide cross-environment evidence against
  the committed numeric summaries. Corrupt-database and actual file-permission
  denial are covered by the M3 failure test on ordinary macOS/Linux users.
- The three UML images are present in `docs/`. The shared M2 document still has
  placeholder wording around its diagrams; it was not rewritten during M3 review.
- No additional unmet feature was identified in the reviewed requirements.
  Teammates still need to verify any AI sessions not documented in this repository.
