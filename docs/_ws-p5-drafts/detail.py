import csv, sys, collections
names = sys.argv[1:]
rows = list(csv.DictReader(open('data/02_intermediate/state_variable_audit/occurrences.csv')))
for n in names:
    sel = [r for r in rows if r['name'] == n and r['location'] in ('card_sv', 'snapshot_sv')]
    print(f"\n##### {n}: {len(sel)} sv entries")
    # group by (unit-short, range) to show scale usage
    grp = collections.defaultdict(list)
    for r in sel:
        u = r['unit'][:60]
        grp[(u, r['range_lo'], r['range_hi'], r['value_type'])].append((r['card_id'].replace('machine:', 'm:').replace('place:', 'p:'), r['value'][:40]))
    for k, v in sorted(grp.items(), key=lambda kv: -len(kv[1])):
        print(f"  unit={k[0]!r} range=[{k[1]},{k[2]}] type={k[3]} n={len(v)}")
        print("     ", v[:8])
