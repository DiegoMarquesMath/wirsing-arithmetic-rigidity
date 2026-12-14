#!/usr/bin/env python3
"""Validate recorded provenance and report complete mathematical-domain coverage.

This script checks the consistency of completed execution records and their
files. It does not replace execution of the exact C++ or Fraction checkers.
Incomplete records remain incomplete. For universal group 3, period 1, a full
closed-mu partition is an explicitly recorded alternative to the unsplit run.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
ORIGINAL_COUNTS = [
    [62, 12, 4], [80, 38, 22], [1082, 153, 49], [4, 3, 3],
    [349, 186, 160], [115, 72, 59], [33, 30, 25],
]
SOURCE_HASHES = {
    'shiftcap.cpp': '33894ece4954e46b10d10cea182494c3e8f1c2ed3121422fdd2ae865450e2677',
    'small855.cpp': 'c4dcf996a55fbecad45962a1774ae7c64ff263e72cb3d8a7c61dae4c89b5fd62',
    'universal855.cpp': 'a12f8c963714a95243f092552c65093f186e87aaf0313fe038fff3a9c15e5557',
}
POINTS = [0, 10, 20, 30, 40, 55, 70, 90, 120, 180, 300]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, description):
    if not condition:
        raise ValueError(description)


def read_json(name):
    return json.loads((ROOT / name).read_text())


def checked_log(record, kind):
    path = ROOT / record[kind]
    require(path.is_file(), 'Missing log: ' + str(path))
    require(sha(path) == record[kind + '_sha256'], 'Changed log: ' + str(path))
    return path.read_text()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-complete', action='store_true')
    args = parser.parse_args()
    original = read_json('run_results.json')
    for name, expected in SOURCE_HASHES.items():
        require(sha(ROOT / 'sources' / name) == expected, 'Source changed: ' + name)
        require(original['source_sha256'][name] == expected,
                'Recorded source hash differs: ' + name)
    status = {
        'scope': 'Consistency audit of exact-replay records; not a replacement for the mathematical proof or exact replay.',
        'checked_utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': SOURCE_HASHES,
        'original_record_sha256': sha(ROOT / 'run_results.json'),
        'tables': {}, 'small_degrees': {}, 'universal_regions': [],
        'all_required_computations_passed': False,
    }
    completed_tables = 0
    for v, boxes, calls in [(17, 16314, 2016085), (50, 16246, 2028610)]:
        name = f'shiftcap855_{v}'
        record = original['runs'].get(name, {})
        if record.get('status') != 'passed':
            status['tables'][str(v)] = {'status': record.get('status', 'missing')}
            continue
        require(record['exit_status'] == 0, 'Table nonzero exit: ' + name)
        header = ROOT / record['header']
        supplied = ROOT / 'supplied' / (name + '.h')
        require(header.read_bytes() == supplied.read_bytes(), 'Table mismatch: ' + name)
        require(sha(header) == record['header_sha256'], 'Generated table changed: ' + name)
        log = checked_log(record, 'log')
        require(f'{boxes} boxes, {calls} endpoint evaluations' in log, 'Table counts differ: ' + name)
        require(record['boxes'] == boxes and record['endpoint_evaluations'] == calls,
                'Recorded table counts differ: ' + name)
        independent = read_json(f'independent_shiftcap/replay_{v}.json')
        require(independent['all_checks_passed'] and independent['matches_supplied_table'],
                'Independent table replay not passed: ' + name)
        require(independent['sha256']['table'] == sha(header), 'Independent table hash mismatch')
        require(independent['sha256']['trace'] == sha(ROOT / 'independent_shiftcap' / f'trace_{v}.log'),
                'Independent trace changed')
        require(independent['accepted_boxes'] == boxes, 'Independent box counts differ')
        require(independent['corners_checked'] == 16 * boxes, 'Independent corner counts differ')
        require(independent['small_cells_with_complete_coverage'] == 1820,
                'Independent small-cell coverage differs')
        require(independent['larger_degree_criteria'] == 210, 'Independent large-degree coverage differs')
        status['tables'][str(v)] = {
            'status': 'passed', 'accepted_boxes': boxes,
            'generator_endpoint_evaluations': calls,
            'independent_corners': independent['corners_checked'],
            'exact_minimum_corner_margin': independent['exact_minimum_corner_margin'],
            'table_sha256': sha(header),
        }
        completed_tables += 1
    small = original['runs'].get('small855', {})
    small_ok = small.get('status') == 'passed'
    if small_ok:
        require(small['exit_status'] == 0, 'Small-degree nonzero exit')
        output = checked_log(small, 'stdout')
        checked_log(small, 'stderr')
        require(output.endswith('All comparisons passed.\n'), 'Missing small-degree final marker')
        rows = re.findall(r'n=(\d+) range=(\d+)\.\.(\d+) grid=(\d+) tests=(\d+) leaf=(\d+) least=(\d+)', output)
        require([int(row[0]) for row in rows] == list(range(3, 20)), 'Small-degree coverage differs')
        updates, leaves = sum(int(row[4]) for row in rows), sum(int(row[5]) for row in rows)
        require((updates, leaves) == (4412, 46), 'Small-degree counts differ')
        status['small_degrees'] = {
            'status': 'passed', 'degrees': list(range(3, 20)),
            'updates': updates, 'terminal_boxes': leaves,
            'byte_identical_to_supplied_log': output == (ROOT / 'supplied/small.log').read_text(),
        }
    else:
        status['small_degrees'] = {'status': small.get('status', 'missing')}

    partition = read_json('partition_results.json') if (ROOT / 'partition_results.json').exists() else None
    partition_ok = bool(partition and partition.get('all_strips_passed'))
    partition_count = 0
    partition_least = None
    if partition_ok:
        require(partition['source_sha256'] == SOURCE_HASHES['universal855.cpp'], 'Partition source differs')
        require(partition['dispatcher_sha256'] == sha(ROOT / 'extras/universal_slice.cpp'),
                'Partition dispatcher changed')
        require(partition['mu_endpoints_in_thousandths'] == POINTS, 'Partition endpoints differ')
        require(len(partition['runs']) == len(POINTS) - 1, 'Partition strip count differs')
        for lo, hi in zip(POINTS, POINTS[1:]):
            record = partition['runs'][f'mu_{lo:03d}_{hi:03d}']
            require(record['status'] == 'passed' and record['exit_status'] == 0,
                    'Partition strip did not pass')
            output = checked_log(record, 'stdout')
            checked_log(record, 'stderr')
            m = re.fullmatch(r'v1 group3 mu(\d+)\.\.(\d+) PASS ([\d.]+)s (\d+) calls (\d+) moving (\d+) nodes (\d+) leaves least (\d+)\n', output)
            require(bool(m), 'Unrecognized partition output')
            require((int(m[1]), int(m[2])) == (lo, hi), 'Partition endpoint marker mismatch')
            require(int(m[7]) == record['terminal_boxes'], 'Partition leaf count mismatch')
            partition_count += int(m[7])
            partition_least = int(m[8]) if partition_least is None else min(partition_least, int(m[8]))
        status['partition'] = {
            'status': 'passed', 'strips': len(POINTS) - 1,
            'mu_endpoints_in_thousandths': POINTS,
            'terminal_boxes': partition_count,
            'least_update_units': partition_least,
            'assertions_enabled': partition['assertions_enabled'],
            'sanitizer': partition['sanitizer'],
            'record_sha256': sha(ROOT / 'partition_results.json'),
        }

    completed, all_original, leaves = 0, True, 0
    for group in range(1, 8):
        for period in range(1, 4):
            name = f'universal855_v{period}_g{group}'
            record = original['runs'].get(name, {})
            region = {'group': group, 'period': period, 'status': record.get('status', 'missing')}
            if record.get('status') == 'passed':
                require(record['exit_status'] == 0, 'Universal nonzero exit: ' + name)
                output = checked_log(record, 'stdout')
                checked_log(record, 'stderr')
                m = re.fullmatch(r'v(\d+) group(\d+) PASS ([\d.]+)s (\d+) calls (\d+) moving (\d+) nodes (\d+) leaves least (\d+)\n', output)
                require(bool(m), 'Unrecognized universal output: ' + name)
                require((int(m[1]), int(m[2])) == (period, group), 'Universal region mismatch: ' + name)
                require(int(m[7]) == record['terminal_boxes'],
                        'Recorded universal leaf count mismatch: ' + name)
                region.update(method='original_unsplit', terminal_boxes=int(m[7]),
                              least_update_units=int(m[8]),
                              reference_terminal_boxes=ORIGINAL_COUNTS[group-1][period-1],
                              matches_reference_count=int(m[7]) == ORIGINAL_COUNTS[group-1][period-1])
                leaves += int(m[7]); completed += 1
            elif (group, period) == (3, 1) and partition_ok:
                all_original = False
                region.update(status='passed', method='closed_mu_partition',
                              terminal_boxes=partition_count,
                              least_update_units=partition_least,
                              original_unsplit_status=record.get('status', 'missing'))
                leaves += partition_count; completed += 1
            else:
                all_original = False
            status['universal_regions'].append(region)
    status['universal_regions_passed'] = completed
    status['all_21_original_unsplit_regions_passed'] = all_original
    status['universal_terminal_boxes_in_selected_complete_regions'] = leaves
    status['original_build_overflow_instrumentation'] = {
        record['name']: '-fsanitize=signed-integer-overflow' in record.get('command', [])
        for record in original['builds']
    }
    status['all_required_computations_passed'] = completed_tables == 2 and small_ok and completed == 21
    status['record_consistency_checks_passed'] = True
    out = ROOT / 'verification_summary.json'
    out.write_text(json.dumps(status, indent=2) + '\n')
    print(f'Consistent records: tables {completed_tables}/2, small degrees {int(small_ok)}/1, universal regions {completed}/21.')
    print('All required computations passed:', status['all_required_computations_passed'])
    return int(args.require_complete and not status['all_required_computations_passed'])


if __name__ == '__main__':
    raise SystemExit(main())
