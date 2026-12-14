"""Validate public aggregates; does not validate semantic coding."""
import csv
import json
from pathlib import Path
from itertools import combinations

root = Path(__file__).resolve().parents[1] / "data"
def rows(name):
    with (root / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

meta = json.loads((root / "meta.json").read_text())
n = meta["respondents_analysed"]
assert 0 < n <= meta["respondents_total"] <= meta["replies_total"]
assert meta["synthetic"] is False
ids = {f"C{i}" for i in range(1, 10)} | {"H"}
def counts(name, key):
    records = rows(name)
    result = {}
    for r in records:
        k, v = r[key], int(r["unique_respondents"])
        assert k not in result and 0 <= v <= n
        assert abs(float(r["pct_reported"]) - 100*v/n) <= 0.01
        result[k] = v
    return result

cats = counts("category_counts.csv", "category_id")
subs = counts("subcategory_counts.csv", "subcategory_id")
assert set(cats) == ids
tax = rows("taxonomy.csv")
assert len(tax) == len(subs) == 35
assert {r["subcategory_id"] for r in tax} == set(subs)
for r in tax:
    assert r["category_id"] in cats
    assert r["subcategory_id"].startswith(r["category_id"] + "_")
    assert subs[r["subcategory_id"]] <= cats[r["category_id"]]
for k in cats:
    assert sum(v for s,v in subs.items() if s.startswith(k+"_")) >= cats[k]
pairs = set()
for r in rows("cooccurrence.csv"):
    a,b = r["category_a"],r["category_b"]
    p = frozenset((a,b))
    assert a != b and p not in pairs
    assert max(0,cats[a]+cats[b]-n) <= int(r["unique_respondents"]) <= min(cats[a],cats[b])
    pairs.add(p)
assert pairs == {frozenset(p) for p in combinations(ids,2)}
print("PASS: 10 themes, 35 subthemes, 45 pairs; aggregate consistency only.")
