#!/usr/bin/env python3
"""Profile key uniqueness and timestamps for practice-data.csv (synthetic data).
Usage: python profile_source.py <input.csv> <output_prefix>
Read-only on input; never imputes or alters values. Standard library only."""
import csv, json, sys
from collections import Counter
from datetime import datetime

TS_FMT = "%Y-%m-%dT%H:%M:%SZ"
EXPECTED = ["event_id","order_id","updated_at","region","amount","status"]

def profile_keys(rows, field):
    vals = [r.get(field) for r in rows]
    blank = sum(1 for v in vals if v is None or v.strip() == "")
    nonblank = [v for v in vals if v is not None and v.strip() != ""]
    c = Counter(nonblank)
    dups = {k: n for k, n in c.items() if n > 1}
    return {"total": len(vals), "blank_count": blank, "unique": len(c),
            "duplicate_values": len(dups),
            "excess_duplicate_rows": sum(n-1 for n in dups.values()),
            "duplicate_examples": dict(list(dups.items())[:10])}

def profile_ts(rows, field="updated_at"):
    parsed, bad, nulls = [], [], 0
    for i, r in enumerate(rows, start=2):  # file line number (header=1)
        v = r.get(field)
        if v is None or v.strip() == "":
            nulls += 1; continue
        try: parsed.append((i, datetime.strptime(v, TS_FMT)))
        except ValueError: bad.append({"line": i, "value": v})
    dts = [d for _, d in parsed]
    out_of_order = [parsed[k][0] for k in range(1, len(parsed)) if parsed[k][1] < parsed[k-1][1]]
    gaps = sorted({int((dts[k]-dts[k-1]).total_seconds()) for k in range(1, len(dts))})
    return {"null_count": nulls, "unparseable_count": len(bad), "unparseable_examples": bad[:10],
            "min": min(dts).strftime(TS_FMT) if dts else None,
            "max": max(dts).strftime(TS_FMT) if dts else None,
            "sorted_ascending": len(out_of_order) == 0,
            "out_of_order_lines": out_of_order[:10],
            "distinct_step_seconds": gaps[:10],
            "duplicate_timestamps": len(dts) - len(set(dts)),
            "distinct_days": len({d.date() for d in dts})}

def profile(path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames or []
        rows = list(reader)
    rep = {"source_file": path.split("/")[-1], "record_count": len(rows),
           "field_count": len(fields), "fields": fields,
           "schema_matches_dictionary": fields == EXPECTED,
           "event_id": profile_keys(rows, "event_id"),
           "order_id": profile_keys(rows, "order_id"),
           "updated_at": profile_ts(rows),
           "event_to_order_one_to_one": len({(r["event_id"], r["order_id"]) for r in rows}) == len(rows)
                                        if rows else None}
    amts = []
    for r in rows:
        try: amts.append(float(r["amount"]))
        except (ValueError, KeyError, TypeError): pass
    rep["amount"] = {"non_numeric_or_blank": len(rows)-len(amts),
                     "min": min(amts) if amts else None, "max": max(amts) if amts else None}
    rep["region_counts"] = dict(Counter(r["region"] for r in rows).most_common())
    rep["status_counts"] = dict(Counter(r["status"] for r in rows).most_common())
    return rep

if __name__ == "__main__":
    rep = profile(sys.argv[1])
    json.dump(rep, open(sys.argv[2] + ".json", "w"), indent=2)
    print(json.dumps(rep, indent=2))
