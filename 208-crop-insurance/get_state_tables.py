"""Route 1a: Maharashtra rows of the markdown tables in the 794 Parliament answers.

Reads in/questions-maharashtra.tsv, finds every pipe table with a Maharashtra row, reads the column labels,
and writes one candidate cell per number to raw/state_cells_auto.tsv (for checking by eye).
Run again: it overwrites that one file, nothing is downloaded.
"""
import re, csv, sys
from common import *

STATES = ['andhra', 'arunachal', 'assam', 'bihar', 'chhattisgarh', 'goa', 'gujarat', 'haryana', 'himachal', 'jammu',
          'jharkhand', 'karnataka', 'kerala', 'madhya', 'maharashtra', 'manipur', 'meghalaya', 'mizoram', 'nagaland',
          'odisha', 'orissa', 'punjab', 'rajasthan', 'sikkim', 'tamil', 'telangana', 'tripura', 'uttar', 'west bengal',
          'a & n', 'andaman', 'delhi', 'puducherry', 'chandigarh']


def cells(l):
    return [c.strip().replace('**', '') for c in l.strip().strip('|').split('|')]


def blocks(answer):
    L = answer.split('\n')
    i = 0
    while i < len(L):
        if L[i].lstrip().startswith('|'):
            j = i
            while j < len(L) and (L[j].lstrip().startswith('|') or not L[j].strip()):
                j += 1
            blk = [l for l in L[i:j] if l.strip()]
            ctx = ' '.join(l.strip() for l in L[max(0, i - 4):i] if l.strip())[-300:]
            yield ctx, blk
            i = j
        else:
            i += 1


def flat(blk):
    """Column labels (header rows joined) and the data rows."""
    rws = [cells(l) for l in blk if not re.match(r'^\|[-\s|:]+\|?$', l.strip())]
    hdr, k = [], len(rws)
    for k, r in enumerate(rws):
        if any(any(c.lower().startswith(s) for s in STATES) for c in r[:3]):
            break
        hdr.append(r)
    else:
        k = len(rws)
    n = max(len(r) for r in rws)
    cols = []
    for j in range(n):
        parts = []
        for r in hdr:
            if j < len(r) and r[j] and (not parts or parts[-1] != r[j]):
                parts.append(r[j])
        cols.append(' / '.join(parts))
    return cols, rws[k:]


SEASON_YEAR = re.compile(r'(kharif|rabi)\s*\(?\w*\)?\s*(20\d\d(?:\s*-\s*\d\d)?|\d\d\s*-\s*\d\d)', re.I)
YEAR = re.compile(r'(?<![\d.])(20\d\d)\s*-\s*(\d\d)(?!\d)|year\s*(20\d\d)', re.I)


def period(label):
    """(season, year) from the last season/year words in a label; year as '2016-17'."""
    s = None
    m = list(SEASON_YEAR.finditer(label))
    if m:
        m = m[-1]
        s, y = m.group(1).lower(), re.sub(r'\s', '', m.group(2))
    else:
        m = list(YEAR.finditer(label))
        if not m:
            return None, None
        m = m[-1]
        y = f"{m.group(1)}-{m.group(2)}" if m.group(1) else m.group(3)
        s = 'year'
    if re.fullmatch(r'\d\d-\d\d', y):
        y = '20' + y
    if re.fullmatch(r'20\d\d', y):
        y = f"{y}-{(int(y) + 1) % 100:02d}"
    return s, y


def scheme(text):
    t = text.upper()
    sc = [n for n in ('PMFBY', 'RWBCIS', 'MNAIS', 'NAIS', 'WBCIS', 'NCIP') if re.search(r'\b' + n + r'\b', t)]
    if 'MNAIS' in sc and 'NAIS' in sc and not re.search(r'(?<!M)NAIS', t):
        sc.remove('NAIS')
    return '+'.join(sc) if sc else 'unspecified'


ITEMS = [  # (regex on label, item); first match wins; order matters
    (r'benefit|beneficiar', 'farmers_benefited'),
    (r'farmers?\s*share|premium paid by|farmers?.? premium', 'premium_farmer_rs'),
    (r'goi|central', 'premium_goi_rs'),
    (r'state\s*(govt)?\.?\s*(share|subsidy)', 'premium_state_rs'),
    (r'gross\s*premium|^premium|\bpremium\b', 'premium_rs'),
    (r'claims?\s*paid|paid\s*claims?', 'claims_paid_rs'),
    (r'claims?\s*reported|received\s*claims|estimated\s*claims|total\s*claims|\bclaims\b', 'claims_reported_rs'),
    (r'sum\s*insured|amount\s*insured', 'sum_insured_rs'),
    (r'area\s*(insured|covered)|cropped area insured', 'area_insured_ha'),
    (r'farmers?|applic', 'farmers_enrolled'),
]


def item_unit(label):
    last = label.split(' / ')
    probe = ' / '.join(last[-3:]) if len(last) > 1 else label
    for rx, it in ITEMS:
        if re.search(rx, probe, re.I):
            break
    else:
        return None, None
    u = label.lower()
    if it.endswith('_rs'):
        unit = 'rs_crore' if re.search(r'crore', u) else 'rs_lakh' if re.search(r'lakh', u) else 'rs'
    elif it == 'area_insured_ha':
        unit = 'lakh_ha' if re.search(r'lakh\s*hect', u) else 'ha'
    else:
        unit = 'lakh_number' if re.search(r'\(lakhs?\)|in lakhs?\b', u) and 'rs' not in u else 'number'
    return it, unit


def main():
    out = []
    for q in rows(QUESTIONS):
        for n, (ctx, blk) in enumerate(blocks(q['answer'])):
            if not re.search(r'insur|pmfby|nais|wbcis|claim|premium|bima|ncip', ctx + ' '.join(blk), re.I):
                continue
            cols, data = flat(blk)
            mh = [r for r in data if any(c.lower().startswith('maharashtra') for c in r[:3])]
            for ri, r in enumerate(mh):
                for j, c in enumerate(r):
                    v = num(c)
                    if v is None or j < 2 or j >= len(cols):
                        continue
                    lab = cols[j]
                    it, unit = item_unit(lab)
                    ss, yy = period(lab)
                    out.append([q['id'], q['date'], n, ri, len(mh), j, scheme(ctx + ' ' + lab), ss, yy, it, v, unit, lab[:200]])
    with open(os.path.join(RAW, 'state_cells_auto.tsv'), 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['question_id', 'date', 'table', 'row', 'rows_in_table', 'col', 'scheme', 'season', 'year', 'item', 'value', 'unit', 'label'])
        w.writerows(out)
    print(len(out), 'cells from', len({o[0] for o in out}), 'answers')


if __name__ == '__main__':
    main()
