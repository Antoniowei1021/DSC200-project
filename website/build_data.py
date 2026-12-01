"""Export a minimal presentation dataset from the verified frozen snapshot."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / 'dist'
OUT.mkdir(exist_ok=True)
source = ROOT / 'data/frozen/ucsd_rentals_2026-11-16_102139_PT/listings.json'
rows = json.loads(source.read_text())
# Include provider addresses for identification; exclude contacts and raw responses.
fields = ['formattedAddress','city','price','bedrooms','bathrooms','squareFootage','distanceToCampusMiles','zipCode','propertyType','latitude','longitude']
records = [{k:r[k] for k in fields} for r in rows]
summary = json.loads((ROOT/'results/member_a/summary.json').read_text())
bedrooms = json.loads((ROOT/'results/member_a/rent_by_bedrooms.json').read_text())
distance = {str(n):json.loads((ROOT/f'results/member_a/{name}_bedroom_by_distance.json').read_text()) for n,name in [(1,'one'),(2,'two')]}
(OUT/'data.json').write_text(json.dumps({'snapshot':'2026-11-16','records':records,'summary':summary,'bedrooms':bedrooms,'distance':distance},separators=(',',':'))+'\n')
print(f'Exported {len(records)} records to {OUT / "data.json"}')
