"""Merge raw/parl_rows.tsv (+ raw/portal_rows.tsv when it exists) into the two output CSVs.

Same place, year, season, scheme and item in many answers: the figure of the latest answer is `value`;
the other figures are listed in `other_values` (question id, date, value, unit). Rows are never dropped.
Checks (flags, no deletion): other figures differ by more than 1 percent; claims paid above claims reported;
a district outside the 36 districts stops the run.
"""
import csv, collections
from common import *

SRC = [os.path.join(RAW, f) for f in ('parl_rows.tsv', 'pdf_rows.tsv', 'portal_rows.tsv') if os.path.exists(os.path.join(RAW, f))]
rowsin = []
for p in SRC:
    with open(p, newline='') as f:
        rowsin += list(csv.DictReader(f, delimiter='\t'))

for r in rowsin:  # checks: units are clear, districts are the 36
    assert r['unit'] in FACTOR, r
    assert r['scope'] == 'state' or r['district'] in DISTRICTS, r
    r['base'] = float(r['value']) * FACTOR[r['unit']]

groups = collections.defaultdict(list)
for r in rowsin:
    groups[(r['scope'], r['district'], r['year'], r['season'], r['scheme'], r['item'])].append(r)

out = {'state': [], 'district': []}
for k, g in groups.items():
    g.sort(key=lambda r: (r['source_date'], r['question_id']), reverse=True)
    top = g[0]
    flags = [top['note']] if top['note'] else []
    others = []
    for o in g[1:]:
        if o['base'] != top['base'] or o['question_id'] != top['question_id']:
            others.append(f"{o['question_id']}|{o['source_date']}|{o['value']} {o['unit']}")
        if abs(o['base'] - top['base']) > 0.01 * max(abs(top['base']), 1e-9):
            if 'other_values_differ_over_1pct' not in flags:
                flags.append('other_values_differ_over_1pct')
    out[k[0]].append(dict(district=k[1], year=k[2], season=k[3], scheme=k[4], item=k[5], value=top['value'], unit=top['unit'],
                          value_base=top['base'], question_id=top['question_id'], source_url=top['source_url'],
                          source_date=top['source_date'], other_values='; '.join(others), flag='; '.join(flags)))

# claims paid above claims reported (same place, year, season, scheme) -> flag both rows
for scope, L in out.items():
    idx = {(r['district'], r['year'], r['season'], r['scheme'], r['item']): r for r in L}
    for (d, y, s, sc, it), r in idx.items():
        if it == 'claims_paid_rs':
            rep = idx.get((d, y, s, sc, 'claims_reported_rs'))
            if rep and float(r['value_base']) > float(rep['value_base']) * 1.0001:
                for x in (r, rep):
                    x['flag'] = (x['flag'] + '; ' if x['flag'] else '') + 'claims_paid_above_reported'

for scope, fields, name in (('state', FIELDS_S, 'pmfby_state_maharashtra.csv'), ('district', FIELDS_D, 'pmfby_district.csv')):
    L = sorted(out[scope], key=lambda r: (r['district'], r['year'], r['season'], r['scheme'], r['item']))
    with open(os.path.join(HERE, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(L)
    print(name, len(L), 'rows')

# district totals against the state row of the same answer (a check, printed)
state = {(r['year'], r['season'], r['scheme'], r['item']): r for r in out['state']}
sums = collections.defaultdict(float)
for r in out['district']:
    sums[(r['year'], r['season'], r['scheme'], r['item'])] += float(r['value_base'])
with open(os.path.join(RAW, 'checks.txt'), 'w') as f:
    for k, v in sorted(sums.items()):
        s = state.get(k)
        if s:
            f.write(f"{k}: districts {v:.1f}, state {float(s['value_base']):.1f}, ratio {v / max(float(s['value_base']), 1e-9):.4f}\n")
print(open(os.path.join(RAW, 'checks.txt')).read()[:3000])
