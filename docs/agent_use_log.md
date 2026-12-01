# AI assistance and verification record

This is a factual project-level record reconstructed from repository artifacts
and the recorded work sessions. It is not a personal reflection and does not
claim that a student manually wrote or reviewed every generated line.

## Tools and tasks

- OpenAI coding assistant: source research, RentCast collection scripts,
  pagination diagnosis, preparation and analysis functions, test fixtures,
  documentation, project website, M3 automation and the initial final report.
  A reliably recorded model/version for each historical session is unavailable.
- Python, NumPy, pandas and SQLite: data transformation, independent audits,
  descriptive summaries and offline storage. Matplotlib: original figures.
- unittest: automated correctness and failure tests. Node.js: browser-filter
  parity checks. Git/GitHub: version history and Linux CI.
- ReportLab: repeatable rendering of the report draft to PDF.

No AI was used to generate new housing observations or fill missing rent/area
values. No additional RentCast requests were made during M3 finalization.
Credentials are excluded from the repository and website. The first report
wording is AI-assisted and needs the team's review; the team's personal
reflections, peer assessments and oral answers remain its own work.

## Concrete agent errors and how they were detected

### Collection: offset pagination did not guarantee complete unique records

The initial agent-generated collection strategy fetched six sequential pages
for an API-reported total of 2,690. The result had 2,690 rows but only 2,689 unique
IDs. Treating raw row count as proof of completeness would have been wrong.
The collector's uniqueness/completeness check stopped the freeze and preserved
an incomplete manifest. Inspection identified the tied-date page boundary.
One overlapping request at offset 990 recovered the missing listing; duplicate
contents were compared before deduplication. The final checks established
2,690 unique IDs and the provider-reported total.

Evidence: the unchanged `initial_collection_manifest.json` records
`unique_ids: 2689`, `completeness_verified: false`, and the failed check.
`manifest.json`, the repair page and the final SHA-256/SQLite checks preserve
the resolution. Lesson: verify pagination with stable identifiers, not only
page sizes or a provider's advertised count. This validates the query result,
not coverage of the entire housing market.

### Documentation: stale capability statement

An AI-assisted README still said user filters were not implemented after the
filtering module, CLI and tests had been added. The November 30 repository audit
compared that sentence against `src/ucsd_rentals/filtering.py`, the CLI and passing
tests. Commit `97caa22` corrected the README; M3 also corrected a similar stale
sentence in `functional_test_cases.md`. Lesson: reconcile narrative claims with
current executable behavior and tests, not just earlier plans.

## Controls used during finalization

- Freeze original inputs and verify hashes before/after reconstruction.
- Use hand-calculable fixtures, an independent SQL filter and standard-library
  medians rather than relying only on checks that repeat the same implementation.
- Rebuild twice in new directories and compare numerical and processed outputs.
- Compare nine filter scenarios across the Python and browser implementations.
- Measure performance on actual and explicitly labeled replicated data; report
  what is excluded from timing and retain every measured repetition.
- Inspect rendered report pages and website behavior separately from unit tests.
- Run the same automated checks through GitHub Actions and inspect the result.

## Boundaries

This log summarizes the assistance visible in this repository and work session;
it is not a verbatim prompt transcript or an assertion that unrecorded teammate
sessions used no AI. Each teammate should add any other tools and material
agent failures from their own work before final submission. Students remain
responsible for understanding the entire project and approving submitted claims.

## Map and shared-rent follow-up

AI assistance implemented the Leaflet map, provider-address display, resident
assumptions, per-person cap and CSV columns. No new observations were collected.
New checks cover equal-split arithmetic, invalid inputs, combined bounds, shared
coordinates and export completeness. The initial expected count of missing-area
rows in the 108-row example was one; the test failed and independent SQLite
inspection established two. The expected value was corrected to the source data.
Manual browser review checks the interface separately from the pure logic tests.
