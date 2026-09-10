import csv, collections, glob, yaml, sys
rows = [r for r in csv.DictReader(open('data/02_intermediate/state_variable_audit/occurrences.csv')) if r['location'] in ('card_sv', 'snapshot_sv')]
# 1. numeric > 1 with no declared range (state_emb fallback [0,1] clamps to 1.0)
clamp = collections.Counter(); clamp_cards = collections.defaultdict(set)
for r in rows:
    if r['numeric_value'] and float(r['numeric_value']) > 1.0 and not r['range_lo'] and r['value_type'] != 'bool':
        clamp[r['name']] += 1; clamp_cards[r['name']].add(r['card_id'])
print("values >1 with NO normalization_range (clamped to 1.0 by _normalize fallback):")
for n, c in clamp.most_common():
    print(f"  {n}: {c} entries / {len(clamp_cards[n])} cards")
# 2. declared range violated (value outside [lo,hi])
viol = collections.defaultdict(list)
for r in rows:
    if r['numeric_value'] and r['range_lo'] not in ('', None) and r['value_type'] != 'bool':
        v = float(r['numeric_value']); lo = float(r['range_lo']); hi = float(r['range_hi'])
        if v < lo or v > hi:
            viol[r['name']].append((r['card_id'], v, lo, hi))
print("\nvalues OUTSIDE their own declared range:")
for n, v in viol.items():
    print(f"  {n}: {len(v)} -> {v[:6]}")
# 3. pluralism_index: [0,1]-ranged vs bits
pl = [r for r in rows if r['name'] == 'pluralism_index']
by = collections.Counter((r['unit'][:5], r['range_lo'], r['range_hi']) for r in pl)
print("\npluralism_index (unit,range) groups:", by)
cards_both = collections.defaultdict(set)
for r in pl:
    cards_both[r['card_id']].add('bits' if r['unit'].startswith('bits') or (r['numeric_value'] and float(r['numeric_value']) > 1) else 'frac')
print("cards using pluralism_index in BOTH bits and fraction forms:", [c for c, s in cards_both.items() if len(s) > 1][:10])
# 4. state_emb-relevant: CANONICAL_23 names with any non-numeric value (masked out)
sys.path.insert(0, 'src')
from prime_radiant.embeddings.state import CANONICAL_23
nonnum = collections.Counter(r['name'] for r in rows if r['name'] in CANONICAL_23 and not r['numeric_value'] and r['value_type'] != 'bool')
print("\nCANONICAL_23 entries with non-numeric values (mask=0 in state_emb):", nonnum)
# 5. eci anywhere in cards (scaling_state etc.)
hits = 0
for f in glob.glob('data/01_raw/cards/*.yaml'):
    d = yaml.safe_load(open(f))
    ss = d.get('scaling_state')
    if isinstance(ss, dict) and ss.get('eci') is not None:
        hits += 1
print("\ncards with scaling_state.eci:", hits)
# 6. per-variable: fraction of sv entries WITH a declared range
tot = collections.Counter(r['name'] for r in rows); withr = collections.Counter(r['name'] for r in rows if r['range_lo'] not in ('', None))
print("\nrange-declared share (lowest 15):")
for n, t in sorted(tot.items(), key=lambda kv: withr[kv[0]] / kv[1])[:15]:
    print(f"  {n}: {withr[n]}/{t}")
