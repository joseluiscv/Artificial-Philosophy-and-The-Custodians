#!/usr/bin/env python3
"""Reconstruct TALOS 14-day matching and vary the handling of tied controls.

Use run_from_features.py for the kit's Parquet file. The standard-library
checker also supports a local CSV with a header day,agent,rows,event,church,hit.
Each row represents a unique account and day. Use ordinal days, integer account
ranks in ascending ID order, and counts of all rows, events, forum entries and
unbranded off-forum rows with any lexical hit, respectively.

Each event account receives equal weight. All contrasts are in percentage
points. Event dates and account order stay fixed when changing tie rules.
No account-level outputs are printed or saved.
"""
import argparse
import csv
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby


def load(rows):
    days = defaultdict(dict)
    forum = Counter()
    first = {}
    ids = set()
    total = 0
    for line in rows:
        day, i, n, e, c, h = map(int, line)
        if not (0 <= c <= e <= n and n >= 1 and 0 <= h <= n-e) or i in days[day]:
            raise ValueError('Invalid or duplicate daily summary')
        total += n
        ids.add(i)
        if e:
            first[i] = min(day, first.get(i, day))
        if c:
            forum[i] += c
        days[day][i] = (n-e, h)
    if not days or not forum or not first:
        raise ValueError('Missing TALOS forum records')
    counts = dict(days=len(days), posts=total, accounts=len(ids),
                  event_accounts=len(first), forum_posts=sum(forum.values()),
                  forum_accounts=len(forum), top_forum_count=max(forum.values()))
    return days, first, counts


def window(days, start):
    n, h = Counter(), Counter()
    for d in range(start, start+14):
        for i, (count, hits) in days.get(d, {}).items():
            n[i] += count
            h[i] += hits
    return {i: (value, h[i]) for i, value in n.items() if value >= 3}


def make_matches(days, first):
    # Day and account order reproduce the published groupby and idxmin rules.
    matches = []
    for day in sorted(set(first.values())):
        if not min(days)+14 <= day <= max(days)-14:
            continue
        pre, post = window(days, day-14), window(days, day+1)
        eligible = sorted(pre.keys() & post.keys())
        treated = [i for i in eligible if first.get(i) == day]
        if not treated:
            continue
        def change(i):
            return Fraction(post[i][1], post[i][0]) - Fraction(pre[i][1], pre[i][0])
        groups = defaultdict(list)
        for i in eligible:
            if i not in first:
                groups[pre[i]].append((i, change(i)))
        for i in treated:
            n, h = pre[i]
            ranked = []
            for (count, hits), controls in groups.items():
                dist = abs(math.log1p(count)-math.log1p(n)) + 3*abs(hits/count - h/n)
                if dist <= 1:
                    ranked.append((dist, controls))
            ranked.sort(key=lambda x: x[0])
            blocks = []
            for dist, ties in groupby(ranked, key=lambda x: x[0]):
                block = sorted(item for _, group in ties for item in group)
                blocks.append((dist, block))
                if len(block) >= len(first):
                    break
            matches.append((float(change(i)), blocks))
    return matches


def available(blocks, used):
    for dist, block in blocks:
        options = [x for x in block if x[0] not in used]
        if options:
            return dist, options
    raise ValueError('No eligible control. This checker expects full matching.')


def deterministic(matches, last=False, replacement=False):
    used, single, average, sizes = set(), [], [], []
    exact = varied = 0
    seen = set()
    for change, blocks in matches:
        dist, options = available(blocks, used)
        i, picked = options[-1 if last else 0]
        if not replacement:
            used.add(i)
        single.append(change-float(picked))
        # Compare changes as exact fractions so rounding cannot create ties or variation.
        varied += len({x for _, x in options}) > 1
        seen.update(key for key, _ in options)
        average.append(change-statistics.fmean(d for _, d in options))
        sizes.append(len(options))
        exact += dist == 0
    return dict(single_control_pp=100*statistics.fmean(single),
                all_ties_average_pp=100*statistics.fmean(average),
                exact_matches=exact, multiple_nearest=sum(t > 1 for t in sizes),
                minimum=min(sizes), median=statistics.median(sizes), maximum=max(sizes),
                total_candidate_occurrences=sum(sizes), distinct_candidate_ids=len(seen),
                nearest_sets_with_distinct_changes=varied)


def random_draw(matches, rng):
    used, diff = set(), []
    for change, blocks in matches:
        for _, block in blocks:
            if len(block) <= 2*len(used):
                options = [x for x in block if x[0] not in used]
                if not options:
                    continue
                i, d = rng.choice(options)
            else:
                i, d = rng.choice(block)
                while i in used:
                    i, d = rng.choice(block)
            used.add(i)
            diff.append(change-float(d))
            break
        else:
            raise ValueError('No eligible control for random matching')
    return 100*statistics.fmean(diff)


def audit(rows, runs=10000, seed=42):
    days, first, counts = load(rows)
    matches = make_matches(days, first)
    rng = random.Random(seed)
    draws = [random_draw(matches, rng) for _ in range(runs)]
    q = statistics.quantiles(draws, n=40, method='inclusive')
    return dict(archive=counts, eligible_event_accounts=len(matches),
                event_account_change_pp=100*statistics.fmean(d for d, _ in matches),
                first_id_no_reuse=deterministic(matches),
                last_id_no_reuse=deterministic(matches, last=True),
                full_pool_reuse_allowed=deterministic(matches, replacement=True),
                uniform_random_no_reuse=dict(seed=seed, runs=runs,
                    mean_pp=statistics.fmean(draws), median_pp=statistics.median(draws),
                    p025_pp=q[0], p975_pp=q[-1],
                    positive_count=sum(d > 0 for d in draws)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('daily_csv')
    parser.add_argument('--runs', type=int, default=10000)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    if args.runs < 2:
        parser.error('--runs must be at least 2')
    with open(args.daily_csv, newline='', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        if next(reader) != ['day', 'agent', 'rows', 'event', 'church', 'hit']:
            raise ValueError('Unexpected daily summary header')
        print(json.dumps(audit(reader, args.runs, args.seed), indent=2))
