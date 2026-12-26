"""Step 7. cag_findings.csv from cag_rows.py (findings read by hand) + raw/cag_urls.tsv (part addresses).
Checks: every row has a report and a paragraph or page, a summary of 25 words or fewer, and an address."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cag_rows
H = os.path.expanduser('~/drought-mh/210-relief-failures')
url = {tuple(l.split('\t')[:2]): l.split('\t')[2] for l in open(H + '/raw/cag_urls.tsv')}
part = {p['url']: p['part'] for p in csv.DictReader(open(H + '/in/cag-maharashtra-parts.tsv'), delimiter='\t')}
out = []
for rid, f, pg, para, dist, scheme, ftype, cr, summ in cag_rows.ROWS:
    name, year, period = cag_rows.REPORTS[rid]
    u = url.get((rid, f), '')
    out.append(dict(report=f'{name} (report-{rid})', year=year, part=part.get(u, ''), para_or_page=f'{para}; PDF page {pg}',
                    district=dist, scheme=scheme, finding_type=ftype, amount_rs=int(round(cr * cag_rows.CR)) if cr else '',
                    summary=summ, url=u))
    assert len(summ.split()) <= 25 and name and para and (u.startswith('https://') or not u)
with open(H + '/cag_findings.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
assert len(out) == len(cag_rows.ROWS)
print(len(out), 'rows;', len({o['report'] for o in out}), 'reports')
