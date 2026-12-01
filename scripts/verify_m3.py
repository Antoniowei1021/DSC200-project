"""Rebuild twice, check independent evidence, and verify website/Python parity."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import statistics
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from ucsd_rentals.data import load_snapshot,prepare_data
from ucsd_rentals.filtering import filter_listings
from verify_snapshot import main as verify_snapshot
SNAPSHOT=ROOT/'data/frozen/ucsd_rentals_2026-11-16_102139_PT'


def hashes():
    return {str(p.relative_to(SNAPSHOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in SNAPSHOT.rglob('*') if p.is_file()}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,default=ROOT/'results/m3/validation')
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    checks=[]
    def check(name,condition,detail):
        checks.append({'check':name,'passed':bool(condition),'detail':detail})
        if not condition:raise AssertionError(name)
    verify_snapshot()
    before=hashes()
    source=load_snapshot(SNAPSHOT/'rentals.sqlite')
    prepared=prepare_data(source)
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        for name in ['first','second']:
            run=subprocess.run([sys.executable,str(ROOT/'scripts/run_member_a.py'),'--output',str(folder/name/'results'),'--processed',str(folder/name/'processed')],cwd=ROOT,capture_output=True,text=True)
            (args.output/f'{name}_build.log').write_text(run.stdout+run.stderr)
            check(f'{name}_pipeline_completed',run.returncode==0,'Fresh output directories; no live API calls')
        first=folder/'first/results';second=folder/'second/results'
        tables=[p.name for p in first.glob('*.json') if p.name!='run_manifest.json']
        check('numerical_outputs_repeat_exactly',all(json.loads((first/n).read_text())==json.loads((second/n).read_text()) for n in tables),tables)
        a=json.loads((folder/'first/processed/analysis_listings.json').read_text())
        b=json.loads((folder/'second/processed/analysis_listings.json').read_text())
        check('processed_rows_repeat_exactly',a==b,len(a))
        # JSON round-trip can round floating point source columns; compare SQLite exactly.
        with sqlite3.connect((SNAPSHOT/'rentals.sqlite').as_uri()+'?mode=ro',uri=True) as original, sqlite3.connect((folder/'first/processed/analysis.sqlite').as_uri()+'?mode=ro',uri=True) as derived:
            cols=', '.join('"'+c+'"' for c in source.columns)
            original_rows=original.execute(f'SELECT {cols} FROM listings ORDER BY id').fetchall()
            derived_rows=derived.execute(f'SELECT {cols} FROM analysis_listings ORDER BY id').fetchall()
            check('raw_columns_preserved_exactly',original_rows==derived_rows,{'rows':len(derived_rows),'columns':len(source.columns)})
            check('id_alignment_has_no_join_loss',derived.execute('SELECT COUNT(*),COUNT(DISTINCT id) FROM analysis_listings').fetchone()==(2690,2690),'One-to-one original ID preservation; no external tables joined')
        summary=json.loads((first/'summary.json').read_text())
        check('independent_overall_median',summary['monthly_rent_median_usd']==statistics.median(source.price),3295)
        check('missing_area_denominators',(summary['rent_analysis_n'],summary['area_analysis_n'],summary['missing_area_n'])==(2690,2605,85),summary['area_missing_policy'])
        check('committed_summary_matches_rebuild',summary==json.loads((ROOT/'results/member_a/summary.json').read_text()),'All summary fields')
        for name in ['rent_by_bedrooms','rent_by_distance']:
            check(name+'_fresh_figure',all((first/(name+suffix)).stat().st_size>1000 for suffix in ['.png','.pdf']),'Fresh PNG and PDF produced by this run')
        archived=args.output/'analysis';archived.mkdir(exist_ok=True)
        for p in first.iterdir():
            if p.name!='run_manifest.json':shutil.copyfile(p,archived/p.name)
        web=json.loads((ROOT/'website/dist/data.json').read_text())
        expected=json.loads((SNAPSHOT/'listings.json').read_text())
        fields=list(web['records'][0])
        check('website_export_matches_snapshot',web['records']==[{k:r[k] for k in fields} for r in expected],{'rows':len(web['records']),'fields':fields})
        cases=[{}, {'budget':3000,'bedrooms':1,'distance':3},{'budget':0},{'bedrooms':0},{'distance':20},{'budget':3295,'bedrooms':2,'distance':5},{'residents':2,'maxPerPerson':1500,'bedrooms':1,'distance':3},{'residents':3,'maxPerPerson':1000},{'residents':2,'maxPerPerson':1250,'budget':2300}]
        js="const fs=require('fs');const {filterRecords}=require('./website/dist/filters.js');const d=JSON.parse(fs.readFileSync('website/dist/data.json'));const cases=JSON.parse(process.argv[1]);console.log(JSON.stringify(cases.map(c=>filterRecords(d.records,c).map(r=>[r.price,r.bedrooms,r.distanceToCampusMiles,r.squareFootage,r.zipCode]))));"
        js_results=json.loads(subprocess.run(['node','-e',js,json.dumps(cases)],cwd=ROOT,capture_output=True,text=True,check=True).stdout)
        for i,case in enumerate(cases):
            selected=filter_listings(prepared,max_monthly_rent=case.get('budget'),bedrooms=case.get('bedrooms'),max_distance_miles=case.get('distance'),residents=case.get('residents'),max_per_person_rent=case.get('maxPerPerson'))
            rows=selected[['price','bedrooms','distanceToCampusMiles','squareFootage','zipCode']].values.tolist()
            # Normalize number representations as well as source order.
            def canon(rows):return sorted((float(r[0]),int(r[1]),round(float(r[2]),9),-1 if r[3] is None or str(r[3])=='nan' else float(r[3]),str(r[4])) for r in rows)
            check(f'web_python_parity_{i}',canon(rows)==canon(js_results[i]),{'filters':case,'matches':len(rows)})
        check('third_visualization_has_real_locations','id="atlas"' in (ROOT/'website/dist/index.html').read_text() and len(web['records'])==2690,'Website location plot supplements bedroom and distance figures; manual visual QA is separate')
    check('frozen_files_unchanged',before==hashes(),'All snapshot files checked before and after both builds')
    report={'verified_at_utc':datetime.now(timezone.utc).isoformat(),'all_passed':all(c['passed'] for c in checks),'checks':checks,'limitations':'Plot readability and browser layout were inspected manually; CI verifies data and generated artifacts, not all visual interactions.'}
    (args.output/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'PASS: {len(checks)} M3 acceptance/reproducibility checks')

if __name__=='__main__':main()
