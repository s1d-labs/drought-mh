"""Step 5. Find the pages of the CAG texts (raw/cag-text) that name drought-relief topics.
Writes raw/cag_hits.tsv: report, file, page, keywords, first 300 chars around the first keyword. Run again at will."""
import os, re
H = os.path.expanduser('~/drought-mh/210-relief-failures')
KW = {'drought': r'drought', 'scarcity': r'scarcit', 'famine': r'famine', 'fodder': r'fodder', 'camp': r'cattle camp|chh?avani|chara chhavani',
      'tanker': r'tanker', 'jalyukt': r'jal\s?yukt', 'sdrf': r'SDRF|State Disaster Response Fund|NDRF|Calamity Relief|\bCRF\b',
      'calamity': r'natural calamit|disaster', 'subsidy': r'input subsid', 'insurance': r'crop insurance|fasal bima|PMFBY|\bNAIS\b|weather based crop',
      'rojgar': r'employment guarantee|MGNREGA|MGNREGS|rojgar hami|\bEGS\b', 'relief': r'relief work|relief measure|relief fund|drought relief|famine relief'}
RX = {k: re.compile(v, re.I) for k, v in KW.items()}
out = open(H + '/raw/cag_hits.tsv', 'w'); n = 0
for f in sorted(os.listdir(H + '/raw/cag-text')):
    rid = f.split('_')[0]
    for pg, t in enumerate(open(f'{H}/raw/cag-text/{f}', errors='replace').read().split('\f'), 1):
        hit = [k for k, rx in RX.items() if rx.search(t)]
        if hit:
            m = RX[hit[0]].search(t); sn = re.sub(r'\s+', ' ', t[max(0, m.start() - 150):m.end() + 150])
            out.write(f'{rid}\t{f}\t{pg}\t{",".join(hit)}\t{sn}\n'); n += 1
print(n, 'pages')
