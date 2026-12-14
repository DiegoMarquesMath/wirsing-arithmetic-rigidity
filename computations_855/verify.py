#!/usr/bin/env python3
"""Rebuild and replay the exact 171/200 Wirsing comparisons.

The supplied executables are never used. The analytic proof must be audited
separately; successful replay verifies the implemented finite comparisons.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import threading
import time

ROOT=Path(__file__).resolve().parent
MU_POINTS=[0,10,20,30,40,55,70,90,120,180,300]

def now():
    return datetime.now(timezone.utc).isoformat()

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--compiler',default='g++')
    parser.add_argument('--optimization',choices=['0','1','2','3'],default='2')
    parser.add_argument('--sanitize',action='store_true')
    parser.add_argument('--partition-group3',action='store_true',
                        help='Replace group 3, period 1 by ten closed mu strips; preserve all other checks.')
    args=parser.parse_args()
    if args.jobs<1:
        parser.error('--jobs must be positive')
    for name in ['build','logs','generated']:
        (ROOT/name).mkdir(exist_ok=True)
    flags=['-std=c++17','-O'+args.optimization]
    if args.sanitize:
        flags+=['-fsanitize=signed-integer-overflow','-fno-sanitize-recover=all']
    data={'scope':'Implemented exact comparisons; analytic reductions audited separately.',
          'target':'171/200 for every integer degree n>=1',
          'coverage_mode':'20 original regions plus 10 closed mu strips' if args.partition_group3 else '21 original unsplit regions',
          'started_utc':now(),'finished_utc':None,'builds':[],'runs':{},
          'source_sha256':{p.name:digest(p) for p in sorted((ROOT/'sources').glob('*.cpp'))},
          'supplied_header_sha256':{p.name:digest(p) for p in sorted((ROOT/'supplied').glob('*.h'))},
          'compiler_version':subprocess.run([args.compiler,'--version'],capture_output=True,text=True).stdout,
          'all_comparisons_passed':False}
    partition=None
    if args.partition_group3:
        partition={'scope':'Original universal group 3, period 1, partitioned in mu.',
                   'comparison_source_unchanged':True,
                   'source_sha256':digest(ROOT/'sources/universal855.cpp'),
                   'dispatcher_sha256':digest(ROOT/'extras/universal_slice.cpp'),
                   'build_command':None,'compiler_version':data['compiler_version'],
                   'assertions_enabled':True,'sanitizer':args.sanitize,
                   'started_utc':data['started_utc'],'finished_utc':None,
                   'all_strips_passed':False,'mu_endpoints_in_thousandths':MU_POINTS,
                   'runs':{}}
    lock=threading.Lock()
    def save():
        p=ROOT/'run_results.json';q=p.with_suffix('.json.tmp')
        q.write_text(json.dumps(data,indent=2)+'\n');q.replace(p)
        if partition is not None:
            p=ROOT/'partition_results.json';q=p.with_suffix('.json.tmp')
            q.write_text(json.dumps(partition,indent=2)+'\n');q.replace(p)
    def build(name,includes=(),source=None):
        source=ROOT/'sources'/(name+'.cpp') if source is None else ROOT/source
        command=[args.compiler,*flags,*['-I'+str(ROOT/i) for i in includes],
                 str(source),'-o',str(ROOT/'build'/name)]
        record={'name':name,'source':str(source.relative_to(ROOT)),
                'source_sha256':digest(source),'command':command,'started_utc':now(),'status':'building'}
        with lock:
            data['builds'].append(record);save()
        start=time.monotonic()
        result=subprocess.run(command,capture_output=True,text=True)
        log=ROOT/'logs'/('build_'+name+'.log');log.write_text(result.stdout+result.stderr)
        with lock:
            record.update(status='built' if result.returncode==0 else 'failed',
                          finished_utc=now(),elapsed_seconds=round(time.monotonic()-start,3),
                          exit_status=result.returncode,log=str(log.relative_to(ROOT)),
                          log_sha256=digest(log))
            save()
        if result.returncode:
            raise RuntimeError('Build failed: '+name+'; see '+str(log))
        return command
    save()
    build('shiftcap')
    def table(v):
        name='shiftcap855_'+str(v)
        command=[str(ROOT/'build/shiftcap'),'855',str(v)]
        header=ROOT/'generated'/(name+'.h');log=ROOT/'logs'/(name+'.log')
        with lock:
            data['runs'][name]={'status':'running','started_utc':now(),'command':command};save()
        start=time.monotonic()
        with header.open('w') as output,log.open('w') as err:
            result=subprocess.run(command,stdout=output,stderr=err)
        identical=header.read_bytes()==(ROOT/'supplied'/header.name).read_bytes()
        text=log.read_text()
        match=re.search(r'(\d+) boxes, (\d+) endpoint evaluations',text)
        passed=result.returncode==0 and identical and match is not None
        record={'status':'passed' if passed else 'failed_or_mismatched',
                'finished_utc':now(),'exit_status':result.returncode,
                'elapsed_seconds':round(time.monotonic()-start,3),
                'header':str(header.relative_to(ROOT)),'header_sha256':digest(header),
                'byte_identical_to_supplied':identical,'log':str(log.relative_to(ROOT)),
                'log_sha256':digest(log)}
        if match:
            record.update(boxes=int(match[1]),endpoint_evaluations=int(match[2]))
        with lock:
            data['runs'][name].update(record);save()
        print(name,record['status'],record['elapsed_seconds'],flush=True)
        return passed
    with ThreadPoolExecutor(max_workers=min(2,args.jobs)) as pool:
        table_ok=list(pool.map(table,[17,50]))
    if not all(table_ok):
        data['finished_utc']=now();save();return 1
    with ThreadPoolExecutor(max_workers=min(2,args.jobs)) as pool:
        futures=[pool.submit(build,'small855'),pool.submit(build,'universal855',['generated'])]
        for future in futures:
            future.result()
    if partition is not None:
        partition['build_command']=build('universal_slice',['generated'],'extras/universal_slice.cpp')
        save()
    # Larger groups start early to reduce the final waiting time. Every group is run.
    tasks=[('small855','small855',[])]
    for group in [5,3,6,7,4,1,2]:
        for period in [1,2,3]:
            if args.partition_group3 and (group,period)==(3,1):
                data['runs']['universal855_v1_g3']={
                    'status':'replaced_by_closed_mu_partition',
                    'replacement_record':'partition_results.json'}
                for low,high in zip(MU_POINTS,MU_POINTS[1:]):
                    tasks.append((f'partition_mu_{low:03d}_{high:03d}','universal_slice',[str(low),str(high)]))
            else:
                tasks.append((f'universal855_v{period}_g{group}','universal855',[str(group),str(period)]))
    for name,_,_ in tasks:
        data['runs'][name]={'status':'queued'}
        if name.startswith('partition_'):
            partition['runs'][name[len('partition_'):]]=data['runs'][name]
    save()
    def run(task):
        name,binary,arguments=task
        command=[str(ROOT/'build'/binary),*arguments]
        stdout=ROOT/'logs'/(name+'.stdout.log')
        stderr=ROOT/'logs'/(name+'.stderr.log')
        start=time.monotonic()
        with lock:
            data['runs'][name]={'status':'running','started_utc':now(),'command':command,
                               'stdout':str(stdout.relative_to(ROOT)),
                               'stderr':str(stderr.relative_to(ROOT))}
            if name.startswith('partition_'):
                low,high=map(int,arguments)
                data['runs'][name].update(mu_low=low,mu_high=high)
                partition['runs'][name[len('partition_'):]]=data['runs'][name]
            save()
        with stdout.open('w') as out,stderr.open('w') as err:
            result=subprocess.run(command,stdout=out,stderr=err)
        output=stdout.read_text()
        marker='All comparisons passed.' if name=='small855' else ' PASS '
        passed=result.returncode==0 and marker in output
        record={'status':'passed' if passed else 'failed_or_inconclusive',
                'finished_utc':now(),'exit_status':result.returncode,
                'elapsed_seconds':round(time.monotonic()-start,3),
                'stdout_sha256':digest(stdout),'stderr_sha256':digest(stderr)}
        if name=='small855':
            rows=re.findall(r'n=(\d+) range=(\d+)\.\.(\d+) grid=(\d+) tests=(\d+) leaf=(\d+) least=(\d+)',output)
            record['degrees']=[int(row[0]) for row in rows]
            record['updates']=sum(int(row[4]) for row in rows)
            record['terminal_boxes']=sum(int(row[5]) for row in rows)
            record['matches_supplied_log']=output==(ROOT/'supplied/small.log').read_text()
            passed=passed and record['degrees']==list(range(3,20))
        elif binary=='universal_slice':
            match=re.search(r'v1 group3 mu(\d+)\.\.(\d+) PASS ([\d.]+)s (\d+) calls (\d+) moving (\d+) nodes (\d+) leaves least (\d+)',output)
            passed=passed and match is not None
            if match:
                low,high=map(int,arguments)
                passed=passed and (int(match[1]),int(match[2]))==(low,high)
                record.update(cpu_seconds=float(match[3]),calls=int(match[4]),moving_calls=int(match[5]),
                              nodes=int(match[6]),terminal_boxes=int(match[7]),least_update_units=int(match[8]))
        else:
            match=re.search(r'v(\d+) group(\d+) PASS ([\d.]+)s (\d+) calls (\d+) moving (\d+) nodes (\d+) leaves least (\d+)',output)
            passed=passed and match is not None
            if match:
                expected_group,expected_period=map(int,arguments)
                passed=passed and int(match[1])==expected_period and int(match[2])==expected_group
                record.update(period=int(match[1]),group=int(match[2]),cpu_seconds=float(match[3]),
                              calls=int(match[4]),moving_calls=int(match[5]),nodes=int(match[6]),
                              terminal_boxes=int(match[7]),least_update_units=int(match[8]))
        record['status']='passed' if passed else 'failed_or_inconclusive'
        with lock:
            data['runs'][name].update(record);save()
        print(name,record['status'],record['elapsed_seconds'],flush=True)
        return passed
    statuses=[]
    try:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures=[pool.submit(run,task) for task in tasks]
            for future in as_completed(futures):
                statuses.append(future.result())
    except KeyboardInterrupt:
        with lock:
            for value in data['runs'].values():
                if value['status'] in ('queued','running'):
                    value['status']='interrupted'
            data['finished_utc']=now()
            if partition is not None:
                partition['finished_utc']=data['finished_utc']
            save()
        raise
    data['finished_utc']=now()
    data['all_comparisons_passed']=all(statuses)
    if partition is not None:
        partition['finished_utc']=data['finished_utc']
        partition['all_strips_passed']=all(item['status']=='passed' for item in partition['runs'].values())
        if partition['all_strips_passed']:
            partition['terminal_boxes']=sum(item['terminal_boxes'] for item in partition['runs'].values())
    if data['all_comparisons_passed']:
        data['universal_terminal_boxes']=sum(value.get('terminal_boxes',0) for name,value in data['runs'].items() if name.startswith(('universal855','partition_')))
    save()
    return 0 if all(statuses) else 1

if __name__=='__main__':
    raise SystemExit(main())
