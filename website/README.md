# UCSD Rental Atlas project website

Static presentation site with a relative-location graphic, bedroom medians,
distance-band median/IQR charts, three optional AND-combined filters,
pagination and CSV export. All values come from the November 16 snapshot.

## Build and preview

From the repository root:

```sh
python3 website/build_data.py
python3 -m http.server 8765 --directory website/dist
```

Open http://localhost:8765. No API key, live data collection, npm dependencies
or build service is needed. The `dist/` directory is portable to static hosts.
The page uses modern browsers supporting fetch and SVG.

## Data and semantics

`build_data.py` exports only fields needed for this presentation; addresses,
provider IDs, contacts and raw responses are omitted. Frozen source files are
never changed. Source terms still apply to the exported data.

Budget and distance bounds are inclusive; bedrooms are exact. All filters
combine with AND. Blank fields impose no limit. The 10-mile snapshot remains
the maximum search universe even if a larger distance is entered. Missing area
stays in monthly-rent comparisons. Results sort by ascending rent then distance.
CSV exports all matching rows, not only the current page. No account data or
API credentials are sent from the browser.

The site is a historical research presentation, not a live apartment service.
Its new visualizations do not replace the remaining M3 CI, scaling measurement,
report, dependency pinning or complete agent-use log requirements.

Visual direction inspired by the reference RSIAgent project page supplied by
the team. Layout and code are original; no branding or research assets copied.
AI assistance was used to build and validate this website.
