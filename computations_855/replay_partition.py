#!/usr/bin/env python3
"""Replay original period-1/group-3 as closed mu strips.

The comparison source is unchanged. Each strip starts with the original lower
bound sigma=0.070; no lower bound is imported from an unfinished computation.
"""
from datetime import datetime,timezone
import hashlib,json,re,subprocess,time
from pathlib import Path

ROOT=Path(__file__).resolve().parent
POINTS=[0,10,20,30,40,55,70,90,120,180,300]

def now():return datetime.now(timezone.utc).isoformat()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    assert POINTS[0]==0 and POINTS[-1]==300
    assert all(a<b for a,b in zip(POINTS,POINTS[1:]))
    control=ROOT/'partition_workers.txt'
    if not control.exists():control.write_text('2\n')
    for directory in ['build','logs']:(ROOT/directory).mkdir(exist_ok=True)
    command=['g++','-std=c++17','-O2','-I'+str(ROOT/'generated'),
             str(ROOT/'extras/universal_slice.cpp'),'-o',str(ROOT/'build/universal_slice_o2')]
    build=subprocess.run(command,capture_output=True,text=True)
    (ROOT/'logs/build_universal_slice_o2.log').write_text(build.stdout+build.stderr)
    if build.returncode:return build.returncode
    records={'scope':'Original universal group 3, period 1, partitioned in mu.',
             'comparison_source_unchanged':True,
             'source_sha256':sha(ROOT/'sources/universal855.cpp'),
             'dispatcher_sha256':sha(ROOT/'extras/universal_slice.cpp'),
             'build_command':command,'assertions_enabled':True,'sanitizer':False,
             'started_utc':now(),'finished_utc':None,'all_strips_passed':False,
             'mu_endpoints_in_thousandths':POINTS,'runs':{}}
    pending=[]
    for low,high in zip(POINTS,POINTS[1:]):
        name=f'mu_{low:03d}_{high:03d}'
        records['runs'][name]={'status':'queued','mu_low':low,'mu_high':high}
        pending.append((name,low,high))
    def save():
        p=ROOT/'partition_results.json';q=p.with_suffix('.json.tmp')
        q.write_text(json.dumps(records,indent=2)+'\n');q.replace(p)
    save()
    live={}
    while pending or live:
        try:capacity=max(1,min(4,int(control.read_text().strip())))
        except (OSError,ValueError):capacity=2
        while pending and len(live)<capacity:
            name,low,high=pending.pop(0)
            stdout=ROOT/'logs'/('partition_'+name+'.stdout.log')
            stderr=ROOT/'logs'/('partition_'+name+'.stderr.log')
            out=stdout.open('w');err=stderr.open('w')
            cmd=[str(ROOT/'build/universal_slice_o2'),str(low),str(high)]
            process=subprocess.Popen(cmd,stdout=out,stderr=err)
            live[name]=(process,out,err,time.monotonic(),stdout,stderr)
            records['runs'][name].update(status='running',started_utc=now(),command=cmd,
                stdout=str(stdout.relative_to(ROOT)),stderr=str(stderr.relative_to(ROOT)))
            save()
        for name,state in list(live.items()):
            process,out,err,start,stdout,stderr=state
            code=process.poll()
            if code is None:continue
            out.close();err.close()
            match=re.search(r'v1 group3 mu(\d+)\.\.(\d+) PASS ([\d.]+)s (\d+) calls (\d+) moving (\d+) nodes (\d+) leaves least (\d+)',stdout.read_text())
            passed=code==0 and match is not None
            item=records['runs'][name]
            item.update(status='passed' if passed else 'failed_or_inconclusive',
                        finished_utc=now(),exit_status=code,
                        elapsed_seconds=round(time.monotonic()-start,3),
                        stdout_sha256=sha(stdout),stderr_sha256=sha(stderr))
            if match:
                assert (int(match[1]),int(match[2]))==(item['mu_low'],item['mu_high'])
                item.update(cpu_seconds=float(match[3]),calls=int(match[4]),moving_calls=int(match[5]),
                            nodes=int(match[6]),terminal_boxes=int(match[7]),least_update_units=int(match[8]))
            del live[name];save()
            print(name,item['status'],item['elapsed_seconds'],flush=True)
        if live:time.sleep(.5)
    records['finished_utc']=now()
    records['all_strips_passed']=all(item['status']=='passed' for item in records['runs'].values())
    if records['all_strips_passed']:
        records['terminal_boxes']=sum(item['terminal_boxes'] for item in records['runs'].values())
    save()
    return 0 if records['all_strips_passed'] else 1

if __name__=='__main__':raise SystemExit(main())
