#!/usr/bin/env python3
"""Run the TALOS tie checker in memory on the published protocol's output.

Optional verification checks each input against the kit's original manifest.
No network requests, data exports or account listings.
"""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import math
import sys

from check_talos_ties import audit

MANIFEST = '247b20e35068f400e968a8ccc90b9b8f530cffbb3a18603f652d35ea7521885b'
FEATURES = 'c89a832fede4ff8f56cfa5e0c77bd1623b063c9aa89e90280c7bdd6d8a8e5fc2'
REVISION = '9ba2ddf77355e6f016274730e65c21e0506a1152'


def digest(path):
    h = sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def verify(root):
    log = root / 'download.log'
    if digest(log) != MANIFEST:
        raise ValueError('The download manifest does not match the published kit.')
    revision, *records = log.read_text(encoding='utf-8').splitlines()
    if revision != 'revision ' + REVISION or len(records) != 100:
        raise ValueError('Unexpected revision or partition count.')
    required = set()
    for item in records:
        day, size, checksum = item.split()
        part = root / 'posts' / (day + '.parquet')
        required.add(part.name)
        if part.stat().st_size != int(size) or digest(part) != checksum:
            raise ValueError('Mismatched partition ' + day)
    if required != {p.name for p in (root / 'posts').glob('*.parquet')}:
        raise ValueError('Unexpected local partition set.')
    print('Verified the original manifest and all 100 partitions.', file=sys.stderr)


def run(root):
    import pandas as pd

    features = root / 'features.parquet'
    if digest(features) != FEATURES:
        print('Feature bytes differ from the reference. Check the inputs and library versions.',
              file=sys.stderr)
    else:
        print('Feature bytes match the published checksum.', file=sys.stderr)
    d = pd.read_parquet(features, columns=['day', 'agent', 'church', 'event', 'any_norm'])
    d['agent'] = pd.factorize(d.agent, sort=True)[0]
    d['hit'] = d.any_norm & ~d.event
    daily = d.groupby(['day', 'agent']).agg(
        rows=('day', 'size'), event=('event', 'sum'), church=('church', 'sum'),
        hit=('hit', 'sum')).reset_index()
    del d
    result = audit(daily.itertuples(index=False, name=None))
    with (root / 'results.json').open(encoding='utf-8') as f:
        original = json.load(f)
    expected = original['matched']
    if (original['posts'] != result['archive']['posts'] or
            original['accounts'] != result['archive']['accounts'] or
            expected['n'] != result['eligible_event_accounts'] or
            not math.isclose(100 * expected['did'], result['first_id_no_reuse']['single_control_pp'],
                             rel_tol=0, abs_tol=1e-10)):
        raise ValueError('Reconstructed counts or first-ID estimate disagree with results.json.')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit', type=Path, help='Directory containing the kit analysis.py')
    parser.add_argument('--verify-inputs', action='store_true', help='Verify raw files and exit')
    args = parser.parse_args()
    if args.verify_inputs:
        verify(args.kit)
    else:
        run(args.kit)
