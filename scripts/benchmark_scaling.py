"""Measure pipeline scaling in fresh processes; replication is synthetic, not new data."""
import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import resource
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from ucsd_rentals.data import load_snapshot, prepare_data, group_summary
from ucsd_rentals.filtering import filter_listings
SNAPSHOT = ROOT/'data/frozen/ucsd_rentals_2026-11-16_102139_PT/rentals.sqlite'


def measure(database, folder):
    times = {}
    def timed(name,fn):
        start = time.perf_counter()
        value = fn()
        times[name] = time.perf_counter()-start
        return value
    source = timed('load',lambda:load_snapshot(database))
    prepared = timed('prepare',lambda:prepare_data(source))
    timed('summarize',lambda:[group_summary(prepared,'bedroom_count'),group_summary(prepared,'distance_band'),group_summary(prepared,'zipCode')])
    matched = timed('filter',lambda:filter_listings(prepared,max_monthly_rent=3000,bedrooms=1,max_distance_miles=3))
    def export():
        frame = prepared.copy()
        for col in ['distance_band','bedroom_plot_group']:
            frame[col] = frame[col].astype('string')
        with sqlite3.connect(folder/'analysis.sqlite') as db:
            frame.to_sql('analysis_listings',db,index=False,if_exists='replace')
            db.execute('CREATE UNIQUE INDEX idx_analysis_id ON analysis_listings(id)')
        frame.to_json(folder/'analysis.json',orient='records',double_precision=12)
        matched.to_csv(folder/'filtered.csv',index=False)
    timed('export',export)
    times['total'] = sum(times.values())
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {'rows':len(source),'matched':len(matched),'seconds':times,'peak_process_rss_mib':peak/(1024**2 if sys.platform=='darwin' else 1024)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'results/m3/scaling')
    parser.add_argument('--repeats',type=int,default=5)
    parser.add_argument('--worker',type=Path)
    args = parser.parse_args()
    if args.worker:
        with tempfile.TemporaryDirectory() as folder:
            print(json.dumps(measure(args.worker,Path(folder))))
        return
    if args.repeats<3:
        parser.error('At least three repeats are required')
    args.output.mkdir(parents=True,exist_ok=True)
    source = load_snapshot(SNAPSHOT)
    all_results=[]
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        for size in [100,500,1000,len(source),len(source)*2,len(source)*5,len(source)*10]:
            factor=size/len(source)
            input_kind='subsample' if size<len(source) else ('original' if size==len(source) else 'synthetic')
            if size==len(source):
                database=SNAPSHOT
            else:
                import pandas as pd
                if size<len(source):
                    expanded=source.sample(n=size,random_state=200).sort_values('id').reset_index(drop=True)
                else:
                    chunks=[]
                    for i in range(int(factor)):
                        frame=source.copy()
                        frame['id']=frame['id']+f'__replica_{i}'
                        chunks.append(frame)
                    expanded=pd.concat(chunks,ignore_index=True)
                database=folder/f'input_{size}.sqlite'
                with sqlite3.connect(database) as db:
                    expanded.to_sql('listings',db,index=False)
                    db.execute('CREATE UNIQUE INDEX idx_input_id ON listings(id)')
            runs=[]
            # One excluded warm-up, then fresh processes for all timed repeats.
            for repeat in range(args.repeats+1):
                result=subprocess.run([sys.executable,__file__,'--worker',str(database)],cwd=ROOT,capture_output=True,text=True,check=True)
                value=json.loads(result.stdout)
                if repeat:runs.append(value)
            stats={name:{'median':statistics.median(r['seconds'][name] for r in runs),'min':min(r['seconds'][name] for r in runs),'max':max(r['seconds'][name] for r in runs)} for name in runs[0]['seconds']}
            record={'factor':factor,'rows':size,'input_kind':input_kind,'sample_seed':200 if input_kind=='subsample' else None,'timings_seconds':stats,'peak_process_rss_mib':max(r['peak_process_rss_mib'] for r in runs),'runs':runs}
            all_results.append(record)
            print(f"{record['rows']:,} rows: total {stats['total']['median']:.4f}s, filter {stats['filter']['median']:.4f}s, peak RSS {record['peak_process_rss_mib']:.1f} MiB",flush=True)
    baseline=next(r for r in all_results if r['input_kind']=='original')
    largest=all_results[-1]
    budget={
        'baseline_total_under_5_seconds':baseline['timings_seconds']['total']['median']<5,
        'baseline_filter_under_0_1_seconds':baseline['timings_seconds']['filter']['median']<0.1,
        '10x_total_under_15_seconds':largest['timings_seconds']['total']['median']<15,
        '10x_peak_rss_under_512_mib':largest['peak_process_rss_mib']<512,
    }
    result={'measured_at_utc':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'platform':platform.system(),'architecture':platform.machine(),'logical_cpus':os.cpu_count(),'packages':{p:importlib.metadata.version(p) for p in ['numpy','pandas']},'repeats':args.repeats,'method':'100/500/1,000 rows are fixed-seed (200) subsamples without replacement; 2,690 is the real snapshot; 2x/5x/10x repeat its rows with unique synthetic IDs. One excluded warm-up per size, fresh worker per repeat. Input construction and imports excluded; filesystem caches may be warm. Total sums load, preparation, 3 grouped summaries, filtering and SQLite/JSON/CSV export; plotting and network are excluded. RSS is whole-worker high-water memory, not incremental allocation.','budget_defined':'M3 finalization; no numeric budget was specified in the repository M2 requirements. See docs/performance_budget.md.','budget_checks':budget,'all_budgets_met':all(budget.values()),'results':all_results}
    (args.output/'benchmark.json').write_text(json.dumps(result,indent=2)+'\n')
    lines=['# Measured scaling','',result['method'],'','| Rows | Load (s) | Prepare (s) | Summarize (s) | Filter (s) | Export (s) | Total (s) | Peak RSS (MiB) |','|---:|---:|---:|---:|---:|---:|---:|---:|']
    for r in all_results:
        lines.append('| '+f"{r['rows']:,}"+' | '+' | '.join(f"{r['timings_seconds'][k]['median']:.4f}" for k in ['load','prepare','summarize','filter','export','total'])+f" | {r['peak_process_rss_mib']:.1f} |")
    lines+=['',f"All stated budgets met on this machine: **{result['all_budgets_met']}**.",'','Raw repeats and min/max times: `benchmark.json`. Timings are machine dependent; repeated rows measure implementation scaling, not new housing-market evidence.']
    (args.output/'benchmark.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':main()
