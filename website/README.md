# UCSD Rental Atlas project website

Static presentation of the November 16, 2026 frozen snapshot: bedroom medians,
distance-band median/IQR charts, an interactive rental map, combined filters,
pagination and CSV export. All 2,690 provider listings remain available.

## Build and preview

```sh
python3 website/build_data.py
python3 -m http.server 8765 --directory website/dist
node --test website/tests/*.test.cjs
```

Open http://localhost:8765. No RentCast key, live collection or npm installation
is needed. The portable `dist/` directory includes Leaflet 1.9.4 locally.
Modern browsers supporting fetch and SVG are required. OpenStreetMap street
tiles require internet; a failed tile request leaves rental points and the table
available. Tile requests reveal the viewed map area and normal request metadata
to the tile provider; rental calculations run locally in the browser.

## Data and semantics

The export includes provider addresses, city, ZIP, prices, property attributes,
coordinates and campus distance. Provider IDs, contacts and raw responses are
omitted. Frozen files are unchanged; source data terms still apply.

Total-budget, per-person-budget and distance bounds are inclusive; bedrooms
are exact. All filters combine with AND. Blank optional fields impose no limit.
The resident count must be a positive integer; the default is one. Estimated
per-person rent is advertised monthly rent divided by that count. Comparisons
use unrounded values; display and CSV round to cents. This is an equal-split
scenario, not verified occupancy, room rent or landlord approval. Some provider
listings may already represent rooms; users must check the underlying listing.
Fees, utilities and concessions are not normalized.

The 10-mile snapshot remains the search universe. Missing area does not remove
a record from rent comparisons. Results sort by rent then distance. Apply updates
the table, count, medians, map and CSV; full-snapshot charts remain unchanged.
CSV exports every matching row with the applied resident count and estimate.

The map supports pan, zoom, total/per-person price labels and table-to-map
location buttons. Exact shared coordinates are grouped; popups retain every
matching address. Shared coordinates do not prove a common community. The source
has no verified apartment-community names, so addresses identify records.

## Third-party components

Leaflet 1.9.4 is vendored from its published npm distribution; its BSD-2-Clause
license is retained in `dist/vendor/leaflet/LICENSE`. Map tiles are served from
https://tile.openstreetmap.org with visible OpenStreetMap attribution. The site
uses ordinary browser caching, no bulk prefetching and a standard Referrer policy.
See https://operations.osmfoundation.org/policies/tiles/ for provider requirements.

Visual direction was inspired by the team's RSIAgent reference page. Layout and
code are original; no branding or research assets were copied. AI assistance was
used; verification and M3 evidence are documented in `docs/agent_use_log.md` and
`docs/m3_acceptance.md`. This is a historical research site, not live availability.
