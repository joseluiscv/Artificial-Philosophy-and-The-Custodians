"""Check SYM-01 synthetic order designs using Python 3.9+ and the standard library."""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

def check(path):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["mock_slot", "position", "task", "arm"]:
            raise ValueError("Expected mock_slot,position,task,arm")
        rows = list(reader)
    tasks = {f"T{i:02}" for i in range(1, 7)}
    if len(rows) != 144:
        raise ValueError("Expected 144 rows")
    slots = defaultdict(dict)
    for row in rows:
        slot, pos, task, arm = (row[k] for k in reader.fieldnames)
        if None in row or not slot or pos not in list("123456") or task not in tasks or arm not in set("ABC"):
            raise ValueError("Invalid slot, position, task, arm or row length")
        if int(pos) in slots[slot]:
            raise ValueError("Repeated slot and position")
        slots[slot][int(pos)] = (task, arm)
    if len(slots) != 24 or any(len(s) != 6 for s in slots.values()):
        raise ValueError("Expected 24 slots and six positions each")
    def balanced(first, second, cells, times):
        counts = Counter((r[first], r[second]) for r in rows)
        return len(counts) == cells and set(counts.values()) == {times}
    checks = {"slot_task":balanced("mock_slot","task",144,1),
              "slot_arm":balanced("mock_slot","arm",72,2),
              "task_arm":balanced("task","arm",18,8),
              "position_arm":balanced("position","arm",18,8),
              "position_task":balanced("position","task",36,4)}
    pairs, arms, boundaries = Counter(), Counter(), defaultdict(set)
    for schedule in slots.values():
        for i in range(1,6):
            (u, a), (v, b) = schedule[i], schedule[i+1]
            pairs[u+">"+v] += 1
            arms[a+b] += 1
            boundaries[u+">"+v].add(i)
    expected = {u+">"+v for u in tasks for v in tasks if u!=v}
    full = set(pairs)==expected and set(pairs.values())=={4}
    return {"margins":checks, "task_pairs_covered":len(expected.intersection(pairs)),
            "task_transitions":dict(sorted(pairs.items())), "arm_transitions":dict(sorted(arms.items())),
            "minimum_distinct_boundaries_per_pair":min(len(boundaries.get(p,())) for p in expected),
            "four_each":full, "extension_met":all(checks.values()) and full and
            all(len(boundaries[p])==4 for p in expected)}

if __name__=="__main__":
    base=Path(__file__).resolve().parent
    files=sys.argv[1:] or [base/"symbiosis-mock-allocation-v0.1.csv",base/"symbiosis-alternative-v1.csv"]
    for file in files:
        print(json.dumps({"file":Path(file).name,**check(file)}, indent=2))
