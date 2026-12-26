"""Route 1: tables in the Parliament answers (in/questions-maharashtra.tsv) -> raw/parl_rows.tsv.

Each recipe names one answer, a text anchor that starts one annexure, and what each number of the
Maharashtra row (or of the district rows) means. A recipe whose row does not have the expected number of
values is skipped and logged (raw/parl_log.txt), never guessed. Nothing is downloaded here.
Run again any time: it only reads the input file and rewrites raw/parl_rows.tsv.
"""
import re, csv
from common import *
from get_state_tables import blocks, flat

# item codes
IT = dict(FE='farmers_enrolled', FB='farmers_benefited', AR='area_insured_ha', SI='sum_insured_rs', PR='premium_rs',
          PF='premium_farmer_rs', PG='premium_goi_rs', PS='premium_state_rs', CR='claims_reported_rs',
          CA='claims_approved_rs', CP='claims_paid_rs', CN='claims_pending_rs', RJ='applications_rejected', PU='premium_subsidy_rs')
UN = dict(n='number', kn='thousand_number', ln='lakh_number', ha='ha', lha='lakh_ha', rl='rs_lakh', rc='rs_crore')
OK_UNITS = {'farmers_enrolled': {'number', 'lakh_number', 'thousand_number'}, 'farmers_benefited': {'number', 'lakh_number'},
            'applications_rejected': {'number'},
            'area_insured_ha': {'ha', 'lakh_ha'}}

Q = {q['id']: q for q in rows(QUESTIONS)}
OUT, LOG = [], []


def add(scope, dist, qid, year, season, scheme, code, unit, value, note=''):
    q = Q[qid]
    item = IT[code]
    assert unit in UN, unit
    u = UN[unit]
    assert u in OK_UNITS.get(item, {'rs_lakh', 'rs_crore'}), (qid, item, u)
    OUT.append([scope, dist, year, season, scheme, item, value, u, qid, q['pdf'], q['date'], note])


def log(m):
    LOG.append(m)


def get_text(qid, src='ans'):
    """One answer as one line of text: the text column of the input file, or the downloaded PDF (route 2)."""
    if src == 'ans':
        return re.sub(r'\s+', ' ', Q[qid]['answer'])
    path = os.path.join(RAW, 'pdf_text', qid + '.txt')
    return re.sub(r'\s+', ' ', open(path).read()) if os.path.exists(path) else ''


# ---------------------------------------------------------------- pipe tables
def pipe(qid, anchor, scheme, rowspecs, rowpick=None, note=''):
    """rowspecs: list (one per Maharashtra row of the table) of lists of (col, season, year, code, unit)."""
    for ctx, blk in blocks(Q[qid]['answer']):
        cols, data = flat(blk)
        if not re.search(anchor, ctx + ' ' + ' | '.join(cols), re.I):
            continue
        mh = [r for r in data if any(c.lower().startswith('maharashtra') for c in r[:3])]
        if rowpick:
            mh = [r for r in mh if re.search(rowpick, ' '.join(r[:3]), re.I)]
        if len(mh) < len(rowspecs):
            log(f'PIPE {qid} {anchor!r}: {len(mh)} Maharashtra rows, {len(rowspecs)} expected')
            return
        for r, spec in zip(mh, rowspecs):
            for col, season, year, code, unit in spec:
                v = num(r[col]) if col < len(r) else None
                if v is not None:
                    add('state', '', qid, year, season, scheme, code, unit, v, note)
        return
    log(f'PIPE {qid} {anchor!r}: table not found')


def seasons(tag_years, codes, cols0, step, unit_by_code):
    """Column spec for blocks of columns, one block per (season, year)."""
    spec, c = [], cols0
    for season, year in tag_years:
        for code in codes:
            spec.append((c, season, year, code, unit_by_code[code]))
            c += 1
    return spec


# ---------------------------------------------------------------- text tables
NUMTOK = r'(?:\d[\d,]*(?:\.\d+)?(?:[eE][+-]?\d+)?|--?|NI|NA)(?![\d-])'
def mrx(label):
    return re.compile(r'(?:\b(20\d\d-\d\d)\s+)?(?:' + label + r')((?:\s+' + NUMTOK + r')+)(?![\w])', re.I)


def tnum(tok):
    return None if tok in ('-', '--', 'NI', 'NA') else num(tok)


def text(qid, anchor, scheme, rowspecs, skip=0, note='', scope='state', src='ans', label='Maharashtra'):
    """rowspecs: one list of (season, year, code, unit) per Maharashtra row after the anchor.
    A spec of None skips a number."""
    t = get_text(qid, src)
    note = ('from the answer PDF; ' if src == 'pdf' else '') + note
    m = re.search(anchor, t, re.I)
    if not m:
        log(f'TEXT {qid} {anchor!r}: anchor not found')
        return
    want = [len(s) for s in rowspecs]
    got = []
    for mm in mrx(label).finditer(t, m.start()):
        toks = mm.group(2).split()
        if len(toks) in want or (len(got) < len(want) and len(toks) == want[len(got)]):
            got.append((mm.group(1), toks))
        if len(got) >= skip + len(rowspecs):
            break
    got = got[skip:]
    if len(got) < len(rowspecs):
        log(f'TEXT {qid} {anchor!r}: found {len(got)} usable rows, {len(rowspecs)} expected')
        return
    for (pre, toks), spec in zip(got, rowspecs):
        if len(toks) != len(spec):
            log(f'TEXT {qid} {anchor!r}: row has {len(toks)} numbers, expected {len(spec)}')
            continue
        for tok, s in zip(toks, spec):
            v = tnum(tok)
            if s is None or v is None:
                continue
            season, year, code, unit = s
            add(scope, '', qid, year, season, scheme, code, unit, v, note)


def ys(years, codes, season='year'):
    """Row spec: for each year the same list of (code, unit) pairs."""
    return [(season, y, c, u) for y in years for c, u in codes]


# ---------------------------------------------------------------- district tables
DRX = re.compile(r'\b(Chhatrapati Sambhajinagar|Chhatrapati|Ahmednagar|Ahmadnagar|Nasik|Chanbdrapur|Amravari|Ahilyanagar|Aurangabad|Osmanabad|Dharashiv|Raigarh|Raigad|Bid|'
                 r'Buldana|Buldhana|Gondiya|Gondia|Akola|Amravati|Beed|Bhandara|Chandrapur|Dhule|Gadchiroli|Hingoli|Jalgaon|Jalna|'
                 r'Kolhapur|Latur|Mumbai City|Mumbai Suburban|Nagpur|Nanded|Nandurbar|Nashik|Palghar|Parbhani|Pune|Ratnagiri|'
                 r'Sangli|Satara|Sindhudurg|Solapur|Thane|Wardha|Washim|Yavatmal)((?:\s+' + NUMTOK + r')+)(?![\w])')


def dtext(qid, anchor, stop, scheme, spec, note='', src='ans', merge=False, trim=False):
    """District rows between anchor and stop (regex). spec: list of (season, year, code, unit) per number.
    merge: the same district under two spellings (Beed and Bid) is added up; a missing figure counts as zero."""
    t = get_text(qid, src)
    note = ('from the answer PDF; ' if src == 'pdf' else '') + note
    m = re.search(anchor, t, re.I)
    if not m:
        log(f'DIST {qid} {anchor!r}: anchor not found')
        return
    end = re.search(stop, t[m.end():], re.I)
    seg = t[m.start(): m.end() + (end.start() if end else len(t))]
    got = {}
    for mm in DRX.finditer(seg):
        d = district(mm.group(1))
        toks = mm.group(2).split()
        if d is None or (d in got and not merge):
            continue
        if trim and len(toks) == len(spec) + 1:  # the serial number of the next row follows the figures
            toks = toks[:len(spec)]
        if len(toks) != len(spec):
            log(f'DIST {qid} {anchor!r}: {mm.group(1)} has {len(toks)} numbers, expected {len(spec)}')
            continue
        vals = [tnum(x) for x in toks]
        if d in got:
            got[d] = [(a or 0) + (b or 0) if (a is not None or b is not None) else None for a, b in zip(got[d], vals)]
        else:
            got[d] = vals
    for d, vals in got.items():
        for v, s_ in zip(vals, spec):
            if s_ is None or v is None:
                continue
            season, year, code, unit = s_
            add('district', d, qid, year, season, scheme, code, unit, v, note)
    miss = set(DISTRICTS) - set(got) - {'Mumbai City', 'Mumbai Suburban'}  # the two Mumbai districts have no insured farmers
    if miss:
        log(f'DIST {qid} {anchor!r}: {len(got)} districts read, 34 expected; missing {sorted(miss)}')


def fact(qid, code, unit, value, year, season='year', scheme='PMFBY', scope='state', dist='', note=''):
    """A figure typed from a sentence or a small table of the answer (the page is named in the note)."""
    add(scope, dist, qid, year, season, scheme, code, unit, value, 'typed from the answer; ' + note)


# =============================================================== recipes
def recipes():
    n, rl, rc, ln, lha, ha = 'n', 'rl', 'rc', 'ln', 'lha', 'ha'
    K, R, Y = 'kharif', 'rabi', 'year'

    # ---- NAIS / MNAIS / WBCIS, pipe tables (2015-2017 answers)
    q = 'ls16-s5-U1345-28.07.2015'
    pipe(q, r'FARMERS COVERED, BENEFITTED AND CLAIMS PAID UNDER NAIS', 'NAIS',
         [[(c, Y, y, code, u) for y, base in zip(['2011-12', '2012-13', '2013-14', '2014-15'], [2, 5, 8, 11])
           for c, code, u in [(base, 'FE', n), (base + 1, 'CP', rl), (base + 2, 'FB', n)]]],
         note='NAIS, all companies; the title of the table says claims paid')
    q = 'ls16-s5-U1171-28.07.2015'
    cu = lambda tags, c0: [(c0 + 4 * i + j, s, y, code, u) for i, (s, y) in enumerate(tags)
                           for j, (code, u) in enumerate([('FE', n), ('AR', ha), ('PR', rl), ('CR', rl)])]
    pipe(q, r'RABI 10-11 / Farmers Insured', 'MNAIS',
         [cu([(R, '2010-11'), (K, '2011-12'), (R, '2011-12'), (K, '2012-13')], 2)], note='MNAIS all companies; claims column not marked reported or paid')
    pipe(q, r'RABI 12-13 / Farmers Insured', 'MNAIS',
         [cu([(R, '2012-13'), (K, '2013-14'), (R, '2013-14'), (K, '2014-15'), (R, '2014-15')], 2)], note='MNAIS all companies; claims column not marked reported or paid')
    q = 'ls16-s8-S128-03.05.2016'
    f4 = lambda s, y, c0: [(c0, s, y, 'FE', n), (c0 + 1, s, y, 'AR', ha), (c0 + 2, s, y, 'CR', rl), (c0 + 3, s, y, 'FB', n)]
    pipe(q, r'KHARIF 2012 / NO\. OF FARMERS COVERED', 'NAIS',
         [f4(K, '2012-13', 2) + f4(R, '2012-13', 6) + f4(K, '2013-14', 10)])
    pipe(q, r'RABI 2013-14 / NO\. OF FARMERS COVERED', 'NAIS', [f4(R, '2013-14', 2) + f4(K, '2014-15', 6)])
    w5 = lambda s, y: [(2, s, y, 'FE', n), (3, s, y, 'AR', ha), (4, s, y, 'PR', rl), (5, s, y, 'CR', rl), (6, s, y, 'FB', n)]
    wsp = [(K, '2012-13'), (R, '2012-13'), (K, '2013-14'), (R, '2013-14'), (K, '2014-15'), (R, '2014-15'), (K, '2015-16'), (R, '2015-16')]
    pipe(q, r'WEATHER BASED CROP INSURANCE SCHEME \(WBCIS\) / ALL COMPANIES COMBINED / No\. of Farmers Insured', 'WBCIS',
         [w5(s, y) for s, y in wsp], note='Rabi 2015-16 is provisional in the source')
    q = 'ls16-s7-U810-01.03.2016'
    g = lambda s, y, c0: [(c0, s, y, 'FE', n), (c0 + 1, s, y, 'PR', rl), (c0 + 2, s, y, 'CR', rl), (c0 + 3, s, y, 'FB', n)]
    pipe(q, r'Kharif 2012 to Rabi 2014-15 Business Statistics', 'NAIS',
         [g(K, '2012-13', 1) + g(R, '2012-13', 5), g(K, '2013-14', 1) + g(R, '2013-14', 5), g(K, '2014-15', 1) + g(R, '2014-15', 5)],
         note='NAIS, Agriculture Insurance Company only')
    q = 'ls16-s12-U436-18.07.2017'
    pipe(q, r'Kharif 2014 / NO\. OF FARMERS COVERED', 'NAIS',
         [[(c, s, y, code, n) for c, s, y, code in [(2, K, '2014-15', 'FE'), (3, K, '2014-15', 'FB'), (4, R, '2014-15', 'FE'),
                                                       (5, R, '2014-15', 'FB'), (6, K, '2015-16', 'FE'), (7, K, '2015-16', 'FB'),
                                                       (8, R, '2015-16', 'FE'), (9, R, '2015-16', 'FB')]]])
    q = 'ls16-s12-U415-18.07.2017'
    a6 = lambda: [(c, s, y, 'AR', ha) for c, s, y in [(2, K, '2012-13'), (3, R, '2012-13'), (4, Y, '2012-13'), (5, K, '2013-14'), (6, R, '2013-14'), (7, Y, '2013-14')]]
    pipe(q, r'AREA INSURED \(IN HA\.\) UNDER NATIONAL AGRICULTURAL INSURANCE SCHEME \(NAIS\)', 'NAIS', [a6()])
    pipe(q, r'WEATHER BASED CROP INSURANCE SCHEME DURING 2012-13 AND 2013-14', 'WBCIS', [a6()])
    q = 'ls16-s10-S85-22.11.2016'
    pipe(q, r'CLAIMS PAID UNDER NATIONAL AGRICULTURAL INSURANCE SCHEME DURING LAST YEAR', 'NAIS',
         [[(2, K, '2015-16', 'CP', rl), (3, R, '2015-16', 'CP', rl)]])
    # ---- all schemes together, yearly
    q = 'ls16-s14-U582-06.02.2018'
    pipe(q, r'No\. of Farmers insured and Benefitted for last 5 years', 'all_schemes',
         [[(2 + 2 * i, Y, y, 'FE', n) for i, y in enumerate(['2012-13', '2013-14', '2014-15', '2015-16', '2016-17'])] +
          [(3 + 2 * i, Y, y, 'FB', n) for i, y in enumerate(['2012-13', '2013-14', '2014-15', '2015-16', '2016-17'])]])
    q = 'ls16-s15-U3398-07.08.2018'
    pipe(q, r'No\. of farmers Covered \(No\.\) / 2014-15', 'all_schemes',
         [[(2 + i, Y, y, 'FE', n) for i, y in enumerate(['2014-15', '2015-16', '2016-17', '2017-18'])] +
          [(6 + i, Y, y, 'CR', rl) for i, y in enumerate(['2014-15', '2015-16', '2016-17', '2017-18'])]],
         note='2017-18 is Kharif 2017 only in the source; claims column is total claims')
    pipe(q, r'Area Insured \(ha\) / 2014-15', 'all_schemes',
         [[(3 + i, Y, y, 'AR', ha) for i, y in enumerate(['2014-15', '2015-16', '2016-17', '2017-18'])]])
    q = 'ls16-s14-U2915-13.03.2018'
    pipe(q, r'AMOUNT INSURED UNDER PMFBY', 'all_schemes',
         [[(2 + i, Y, y, 'SI', rl) for i, y in enumerate(['2014-15', '2015-16', '2016-17', '2017-18'])]],
         note='the title says PMFBY but the years start in 2014-15, so the earlier schemes are in')
    # ---- PMFBY seasons (pipe tables)
    q = 'ls16-s11-U868-07.02.2017'
    pipe(q, r'Farmers Insured, Area Insured and Sum Insured under PMFBY during Kharif 2016', 'PMFBY',
         [[(2, K, '2016-17', 'FE', ln), (3, K, '2016-17', 'AR', lha), (4, K, '2016-17', 'SI', rc)]], note='provisional (Feb 2017)')
    q = 'ls16-s11-U6175-11.04.2017'
    pipe(q, r'area covered under PMFBY and RWBCIS during Kharif 2016', 'PMFBY',
         [[(2, K, '2016-17', 'AR', ha), (3, R, '2016-17', 'AR', ha)]])
    pipe(q, r'area covered under PMFBY and RWBCIS during Kharif 2016', 'RWBCIS',
         [[(4, K, '2016-17', 'AR', ha), (5, R, '2016-17', 'AR', ha)]])
    q = 'ls16-s15-U3435-07.08.2018'
    c6 = lambda s: [(4, s, '2016-17', 'FE', n), (5, s, '2016-17', 'AR', ha), (6, s, '2016-17', 'SI', rl),
                    (7, s, '2016-17', 'PR', rl), (8, s, '2016-17', 'CP', rl), (9, s, '2016-17', 'FB', n)]
    pipe(q, r'Kharif 2016 / State', 'PMFBY', [c6(K)], rowpick=r'maharashtra total')
    pipe(q, r'Universal Sompo GIC Ltd\. Rabi 2016-17', 'PMFBY', [c6(R)], rowpick=r'maharashtra total')
    q = 'ls16-s16-U221-11.12.2018'
    s1 = lambda s, y: [(2, s, y, 'FE', n), (3, s, y, 'PF', rl), (4, s, y, 'CR', rl), (6, s, y, 'CP', rl), (8, s, y, 'FB', n)]
    pipe(q, r'Season-wise details of farmers enrolled, premium collected and claims under PMFBY Kharif 2016', 'PMFBY', [s1(K, '2016-17')])
    pipe(q, r'Annexure RABI 2016-17', 'PMFBY', [s1(R, '2016-17')])
    pipe(q, r'KHARIF 2017', 'PMFBY', [s1(K, '2017-18'), s1(R, '2017-18')], note='Rabi 2017-18 row is partial (claims still pending)')
    q = 'ls16-s16-U145-11.12.2018'
    pipe(q, r'KHARIF 2018 \(Provisional\)', 'PMFBY',
         [[(4, K, '2018-19', 'FE', n), (5, K, '2018-19', 'AR', ha), (6, K, '2018-19', 'SI', rc), (7, K, '2018-19', 'PF', rc),
           (8, K, '2018-19', 'PS', rc), (9, K, '2018-19', 'PG', rc), (10, K, '2018-19', 'PR', rc)]], note='Kharif 2018 provisional (Dec 2018)')
    q = 'ls16-s15-U2198-31.07.2018'
    c9 = lambda s, y, c0: [(c0, s, y, 'FE', n), (c0 + 1, s, y, 'PF', rl), (c0 + 2, s, y, 'PG', rl), (c0 + 3, s, y, 'PS', rl), (c0 + 4, s, y, 'PR', rl),
                           (c0 + 5, s, y, 'CR', rl), (c0 + 6, s, y, 'CA', rl), (c0 + 7, s, y, 'CP', rl), (c0 + 8, s, y, 'FB', n)]
    pipe(q, r'Kharif 2016 / Amount in Lakhs / States', 'PMFBY', [c9(K, '2016-17', 1), c9(R, '2016-17', 1)])
    q = 'ls16-s15-U956-24.07.2018'
    c8 = lambda s, y: [(1, s, y, 'PF', rl), (2, s, y, 'PG', rl), (3, s, y, 'PS', rl), (4, s, y, 'PR', rl), (5, s, y, 'CR', rl),
                       (6, s, y, 'CA', rl), (7, s, y, 'CP', rl), (8, s, y, 'FB', n)]
    pipe(q, r'Kharif 2017\* / Rs\. in lakhs / States', 'PMFBY', [c8(K, '2017-18')], note='Kharif 2017 provisional (Jul 2018)')
    pipe(q, r'Rabi 2017-18\* / States', 'PMFBY', [c8(R, '2017-18')], note='Rabi 2017-18 provisional (Jul 2018)')

    # ---- text tables, 2020 onward
    c = lambda *p: list(p)
    text('rs-s252-U678-267692', r'Annexure-I Farmer Applications Benefitted under PMFBY', 'PMFBY',
         [[(K, '2017-18', 'FB', ln), (R, '2017-18', 'FB', ln), (Y, '2017-18', 'FB', ln), (K, '2018-19', 'FB', ln), (R, '2018-19', 'FB', ln),
           (Y, '2018-19', 'FB', ln), (K, '2019-20', 'FB', ln), (R, '2019-20', 'FB', ln), (Y, '2019-20', 'FB', ln)]])
    text('rs-s252-U642-267656', r'Annexure-I Details of Claims paid and farmers benefitted under PMFBY', 'PMFBY',
         [ys(['2016-17', '2017-18', '2018-19', '2019-20'], [('CP', rc), ('FB', ln)])])
    text('rs-s253-U495-269880', r'Annexure State-wise details of coverage under PMFBY during last four years', 'PMFBY',
         [ys([y], [('FE', ln), ('PF', rc), ('PR', rc), ('CR', rc), ('CA', rc), ('CP', rc), ('FB', ln)]) for y in ['2016-17', '2017-18', '2018-19', '2019-20']])
    text('rs-s255-U666-277722', r'Annexure-I FY 2016-17 - PMFBY & RWBCIS Combined', 'PMFBY+RWBCIS',
         [ys([y], [('FE', ln), ('PR', rc), ('CR', rc), ('CP', rc)]) for y in ['2016-17', '2017-18', '2018-19', '2019-20', '2020-21']])
    text('rs-s256-U1141-281879', r'Annexure State-wise details of Premium, Gross Claims and Claims paid', 'PMFBY',
         [ys([y], [('PF', rc), ('PR', rc), ('CR', rc), ('CP', rc), ('CN', rc)]) for y in ['2016-17', '2017-18', '2018-19', '2019-20', '2020-21']])
    sy = [(K, '2017-18'), (R, '2017-18'), (K, '2018-19'), (R, '2018-19'), (K, '2019-20'), (R, '2019-20'), (K, '2020-21'), (R, '2020-21'), (K, '2021-22'), (R, '2021-22')]
    text('rs-s256-U2566-283482', r'Annexure Kharif 2017 Season Crops', 'PMFBY',
         [[(s, y, 'FE', ln), None, None, (s, y, 'PF', rc), (s, y, 'PS', rc), (s, y, 'PG', rc), (s, y, 'PR', rc), (s, y, 'CP', rc)]
          for s, y in sy], note='as on 9 Mar 2022; the last seasons are not settled yet')
    text('rs-s260-U196-297209', r'Annexure Details of State-wise and Kharif and Rabi-wise Farmers Applications enrolled', 'PMFBY',
         [[(s, y, 'FE', ln) for s, y in [(K, '2016-17'), (R, '2016-17'), (K, '2017-18'), (R, '2017-18'), (K, '2018-19'), (R, '2018-19'),
                                       (K, '2019-20'), (R, '2019-20'), (K, '2020-21'), (R, '2020-21'), (K, '2021-22'), (R, '2021-22'),
                                       (K, '2022-23'), (R, '2022-23')]]])
    text('rs-s260-U187-297200', r'Annexure State wise details of Farmers Insured and Area Insured', 'PMFBY+RWBCIS',
         [ys(['2018-19', '2019-20', '2020-21', '2021-22', '2022-23'], [('FE', ln), ('AR', lha)])])
    yy = ['2018-19', '2019-20', '2020-21', '2021-22', '2022-23']
    text('rs-s262-U648-300681', r'Annexure - II State - wise and year - wise details of number of farmer applications enrolled, area insured and claims paid', 'PMFBY',
         [[(K, y, 'FE', ln), (K, y, 'PR', rc), (K, y, 'CP', rc), (R, y, 'FE', ln), (R, y, 'PR', rc), (R, y, 'CP', rc)] for y in yy],
         note='as on 30 Nov 2023; the area column named in the title is not in the table text')
    text('rs-s262-U666-300699', r'Annexure State-wise details of number of farmer applications enrolled, premium collected', 'PMFBY',
         [[(K, y, 'FE', ln), (K, y, 'PF', rc), (K, y, 'PG', rc), (K, y, 'CP', rc)] for y in yy], note='as on 30 Nov 2023')
    text('rs-s262-U666-300699', r'Annexure State-wise details of number of farmer applications enrolled, premium collected', 'PMFBY',
         [[(R, y, 'FE', ln), (R, y, 'PF', rc), (R, y, 'PG', rc), (R, y, 'CP', rc)] for y in yy], skip=5, note='as on 30 Nov 2023')
    y8 = ['2016-17', '2017-18', '2018-19', '2019-20', '2020-21', '2021-22', '2022-23', '2023-24']
    text('ls18-s3-U1267-03.12.2024', r'Annexure-I Year-wise and State-wise details of Number of farmer applications enrolled', 'PMFBY',
         [[(Y, y, 'FE', ln) for y in y8]], note='as on 31 Oct 2024')
    text('ls18-s3-U1267-03.12.2024', r'Annexure-II Details of Premium collected from farmers and claims paid', 'PMFBY',
         [ys(y8[:4], [('PF', rc), ('CP', rc)]), ys(y8[4:], [('PF', rc), ('CP', rc)])], note='as on 31 Oct 2024')
    y5 = ['2019-20', '2020-21', '2021-22', '2022-23', '2023-24']
    text('ls18-s3-S202-10.12.2024', r'Annexure-I State-wise details of number of farmer applications enrolled and acreage', 'PMFBY',
         [ys(y5, [('FE', ln), ('AR', lha)])], note='as on 31 Oct 2024')
    text('ls18-s3-S202-10.12.2024', r'Annexure-III State-wise details of number of premium paid by farmers', 'PMFBY',
         [ys(y5, [('PF', rc), ('CP', rc)])], note='as on 31 Oct 2024')
    text('ls18-s4-U431-04.02.2025', r'Annexure State/UT-wise and year-wise details of claims paid', 'PMFBY+RWBCIS',
         [ys(y8, [('CP', rc)])])
    text('ls18-s4-U346-04.02.2025', r'Annexure Farmer Applications enrolled under PMFBY & RWBCIS as on 31st December 2024', 'PMFBY+RWBCIS',
         [ys(y5, [('FE', n)])], note='as on 31 Dec 2024')
    text('ls18-s4-U3919-25.03.2025', r'Annexure Year-wise details \(including both Kharif and Rabi Seasons\) of area covered', 'PMFBY',
         [ys(y5, [('AR', lha)]) + [None]])
    text('ls18-s4-U4890-01.04.2025', r'Annexure-I State-wise and year-wise details of number of farmers applications covered', 'PMFBY',
         [ys(y5, [('FE', n)]) + ys(y5, [('AR', lha)])], note='as on 31 Jan 2025')
    text('ls18-s4-U5027-01.04.2025', r'Annexure State-wise and year-wise details of farmers share of premium and claims paid', 'PMFBY',
         [ys(y5, [('PF', rc), ('CP', rc)])], note='as on 31 Jan 2025')
    cum = 'cumulative since 2016 (as on 31 Jan 2025)'
    text('ls18-s4-U5026-01.04.2025', r'Annexure The details of insured area, sum insured and claims paid', 'PMFBY',
         [[('cumulative', '2016-17 to 2024-25', 'AR', lha), ('cumulative', '2016-17 to 2024-25', 'SI', rc),
           ('cumulative', '2016-17 to 2024-25', 'CP', rc), ('cumulative', '2016-17 to 2024-25', 'FE', n)]], note=cum + '; the last number is farmer applicants')
    y4 = ['2016-17', '2017-18', '2018-19', '2019-20']
    text('ls18-s5-U2719-05.08.2025', r'Annexure State-wise details of farmers.{0,3} share in premium, GOI Share in premium and claims paid', 'PMFBY',
         [ys(y4, [('PF', rc), ('PG', rc), ('CP', rc)]), ys(['2020-21', '2021-22', '2022-23'], [('PF', rc), ('PG', rc), ('CP', rc)]),
          ys(['2023-24', '2024-25'], [('PF', rc), ('PG', rc), ('CP', rc)]) + [('cumulative', '2016-17 to 2024-25', 'PF', rc),
                                                                              ('cumulative', '2016-17 to 2024-25', 'PG', rc), ('cumulative', '2016-17 to 2024-25', 'CP', rc)]],
         note='as on 30 Jun 2025')
    y9 = y8 + ['2024-25']
    text('ls18-s6-U1609-09.12.2025', r'ANNEXURE-II PMFBY & RWBCIS: State Wise and year-wise details of Claims Paid', 'PMFBY+RWBCIS',
         [ys(y9, [('CP', rc)]) + [('cumulative', '2016-17 to 2024-25', 'CP', rc)]], note='as on 31 Oct 2025')
    cu9 = '2016-17 to 2024-25'
    text('ls18-s6-U2582-16.12.2025', r'Annexure-I PMFBY & RWBCIS: State Wise details from 2016-17 to 2024-25', 'PMFBY+RWBCIS',
         [[('cumulative', cu9, 'FE', n), ('cumulative', cu9, 'PF', rc), ('cumulative', cu9, 'CP', rc), ('cumulative', cu9, 'FB', n)]], note='as on 31 Oct 2025')
    cu5 = '2020-21 to 2024-25'
    text('ls18-s6-U2608-16.12.2025', r'Annexure-I PMFBY & RWBCIS: State Wise Details of Application Enrolled', 'PMFBY+RWBCIS',
         [[('cumulative', cu5, 'FE', n), ('cumulative', cu5, 'CP', rc), ('cumulative', cu5, 'FB', n)]], note='as on 31 Oct 2025')
    text('ls18-s5-U2558-05.08.2025', r'Annexure PMFBY & RWBCIS: State Wise details of farmers.{0,3} share in premium, claims paid', 'PMFBY+RWBCIS',
         [[('cumulative', cu5, 'PF', rc), ('cumulative', cu5, 'CP', rc), ('cumulative', cu5, 'FB', n)]], note='as on 30 Jun 2025')
    text('ls18-s7-U1690-10.02.2026', r'Details of year-wise claims paid under PMFBY & RWBCIS from FY 2020-21 to FY 2024-25', 'PMFBY+RWBCIS',
         [ys(['2020-21', '2021-22', '2022-23', '2023-24', '2024-25'], [('CP', rc)])], note='as on 31 Dec 2025')
    text('ls18-s7-U662-03.02.2026', r'Annexure-I PMFBY & RWBCIS: All India State Wise Claims Report from 2020-21 to 2024-25', 'PMFBY+RWBCIS',
         [[(s, cu5, code, rc) for s in ('kharif', 'rabi') for code in ('CR', 'CP', 'CN')]], note='cumulative 2020-21 to 2024-25, as on 31 Dec 2025')
    text('ls18-s7-U496-03.02.2026', r'Annexure PMFBY & RWBCIS: State Wise Coverage and Claims Report from 2022-23 to 2024-25', 'PMFBY+RWBCIS',
         [[('cumulative', '2022-23 to 2024-25', 'FE', n), ('cumulative', '2022-23 to 2024-25', 'AR', lha), ('cumulative', '2022-23 to 2024-25', 'PF', rc),
           ('cumulative', '2022-23 to 2024-25', 'CR', rc), ('cumulative', '2022-23 to 2024-25', 'CP', rc)]], note='as on 31 Dec 2025')
    text('ls18-s5-U4292-19.08.2025', r'Annexure State-wise details of number of farmer applications enrolled, claims paid and number of farmers benefitted', 'PMFBY+RWBCIS',
         [[(Y, '2022-23', 'FE', n), (Y, '2022-23', 'CP', rc), (Y, '2022-23', 'FB', n), (Y, '2023-24', 'FE', n), (Y, '2023-24', 'CP', rc),
           (Y, '2023-24', 'FB', n), (Y, '2024-25 (to Kharif 2024)', 'FE', n), (Y, '2024-25 (to Kharif 2024)', 'CP', rc), (Y, '2024-25 (to Kharif 2024)', 'FB', n),
           ('cumulative', '2022-23 to 2024-25', 'FE', n), ('cumulative', '2022-23 to 2024-25', 'CP', rc), ('cumulative', '2022-23 to 2024-25', 'FB', n)]],
         note='as on 30 Jun 2025')
    text('ls18-s6-U248-02.12.2025', r'Annexure-II PMFBY & RWBCIS farmers enrolled and claim paid during Kharif 2025', 'PMFBY+RWBCIS',
         [[(K, '2025-26', 'FE', ln), (K, '2025-26', 'CA', rc), (K, '2025-26', 'CP', rc)]], note='Kharif 2025 as on 31 Oct 2025; claims not yet settled')

    # ---- districts
    dy5 = ['2019-20', '2020-21', '2021-22', '2022-23', '2023-24']
    dtext('ls18-s3-S202-10.12.2024', r'Annexure-II District-wise details of number of farmer applications enrolled', r'Annexure-III', 'PMFBY',
          ys(dy5, [('FE', ln), ('AR', lha)]), note='as on 31 Oct 2024')
    dtext('ls18-s3-S202-10.12.2024', r'Annexure-IV District-wise details of number of premium paid by farmers', r'\*{4,}|$', 'PMFBY',
          ys(dy5, [('PF', rc), ('CP', rc)]), note='as on 31 Oct 2024')
    dtext('ls18-s4-U394-04.02.2025', r'Annexure-I District-wise details of number of farmer application insured', r'Annexure-II', 'PMFBY+RWBCIS',
          ys(dy5, [('FE', n)]) + [('cumulative', '2019-20 to 2023-24', 'FE', n)], note='as on 31 Dec 2024')
    dtext('ls18-s4-U394-04.02.2025', r'Annexure-II District-wise details of Claims Paid in Maharashtra', r'\*{4,}|$', 'PMFBY+RWBCIS',
          ys(dy5, [('CP', rc)]) + [('cumulative', '2019-20 to 2023-24', 'CP', rc)], note='as on 31 Dec 2024')
    dtext('ls18-s7-S144-10.02.2026', r'Annexure PMFBY & RWBCIS: District wise details', r'\*{4,}|$', 'PMFBY+RWBCIS',
          [('cumulative', '2022-23 to 2024-25', 'FE', n), ('cumulative', '2022-23 to 2024-25', 'CP', rc), ('cumulative', '2022-23 to 2024-25', 'FB', n)],
          note='as on 31 Dec 2025')
    dtext('ls18-s6-U256-02.12.2025', r'ANNEXURE-II\s+PMFBY & RWBCIS: Details of District-wise', r'\*{4,}|$', 'PMFBY+RWBCIS',
          [('cumulative', cu5, 'FE', n), ('cumulative', cu5, 'FB', n), ('cumulative', cu5, 'CP', rc), ('cumulative', cu5, 'CN', rc)],
          note='as on 31 Oct 2025')

    # ---- route 2: figures read from the answer PDFs (raw/pdf_text, made by get_pdfs.py)
    n, rl, rc, ln, lha, kn = 'n', 'rl', 'rc', 'ln', 'lha', 'kn'
    K, R, Y = 'kharif', 'rabi', 'year'
    P = dict(src='pdf')
    for q, y in [('ls17-s4-U407-15.09.2020', None)]:
        text(q, r'Details of Premium and Claims under PMFBY during 2016-17', 'PMFBY',
             [[(Y, yy, code, rc) for code in ('PF', 'PG', 'PS', 'PR', 'CR', 'CP')] for yy in ['2016-17']], label='Maharashtra Total', **P)
        for yy in ['2017-18', '2018-19', '2019-20']:
            text(q, r'Details of Premium and Claims under PMFBY during ' + yy, 'PMFBY',
                 [[(Y, yy, code, rc) for code in ('PF', 'PG', 'PS', 'PR', 'CR', 'CP')]], label='Maharashtra Total', **P)
    text('ls17-s11-U3275-21.03.2023', r'Annexure-I State/UT-wise and year-wise details of farmer applications covered', 'PMFBY',
         [ys(['2016-17', '2017-18', '2018-19'], [('FE', ln), ('PR', rc)])], **P)
    text('ls17-s11-U3275-21.03.2023', r'Annexure-I State/UT-wise and year-wise details of farmer applications covered', 'PMFBY',
         [ys(['2019-20', '2020-21', '2021-22'], [('FE', ln), ('PR', rc)])], skip=1, **P)
    text('ls17-s14-U327-05.12.2023', r'Annexure State-wise details of No\. of farmer applications and area insured', 'PMFBY',
         [[(Y, '2021-22', 'FE', ln), (Y, '2022-23', 'FE', ln), (Y, '2021-22', 'AR', lha), (Y, '2022-23', 'AR', lha)]], **P)
    text('ls17-s15-U485-06.02.2024', r'Annexure-II State-wise details of claims paid during last 5 years', 'PMFBY',
         [[('cumulative', '2018-19 to 2022-23', 'CP', rc)]], note='as on 31 Dec 2023', **P)
    text('ls17-s5-U23-02.02.2021', r'Maharashtra 2017-18', 'PMFBY', [[(Y, '2017-18', 'FE', ln), (Y, '2017-18', 'PR', rc), (Y, '2017-18', 'CR', rc), (Y, '2017-18', 'CN', rc)]], label=r'Maharashtra ?Total', **P)
    text('ls17-s5-U23-02.02.2021', r'Maharashtra 2018-19', 'PMFBY', [[(Y, '2018-19', 'FE', ln), (Y, '2018-19', 'PR', rc), (Y, '2018-19', 'CR', rc), (Y, '2018-19', 'CN', rc)]], label=r'Maharashtra ?Total', **P)
    text('ls17-s5-U23-02.02.2021', r'Maharashtra 2019-20', 'PMFBY', [[(Y, '2019-20', 'FE', ln), (Y, '2019-20', 'PR', rc), (Y, '2019-20', 'CR', rc), (Y, '2019-20', 'CN', rc)]], label=r'Maharashtra ?Total', **P)
    text('ls17-s14-U1542-12.12.2023', r'District-wide details of number of Farmers beneficiaries', 'PMFBY',
         [ys(['2018-19', '2019-20', '2020-21', '2021-22', '2022-23'], [('FB', ln)])], label='Total State', **P)
    text('rs-s268-U1474-315649', r'Annexure District-wise details of Applications Rejected', 'PMFBY',
         [[(K, '2024-25', 'RJ', n), (R, '2024-25', 'RJ', n)]], label='Grand Total', note='applications rejected by the State after field checks', **P)
    # districts
    for yy in ['2017-18', '2018-19', '2019-20']:
        dtext('ls17-s5-U23-02.02.2021', r'Maharashtra ' + yy, r'Maharashtra ?Total', 'PMFBY',
              [(Y, yy, 'FE', ln), (Y, yy, 'PR', rc), (Y, yy, 'CR', rc), (Y, yy, 'CN', rc)],
              note='the claim column is named Total Claim amount', **P)
    dtext('ls17-s2-U3657-10.12.2019', r'Details of pending Claims \(Provisional\) in Maharashtra', r'\*{4,}', 'PMFBY+RWBCIS',
          [(Y, y, code, rl) for y in ('2016-17', '2017-18', '2018-19') for code in ('CR', 'CP', 'CN')],
          note='provisional; estimated claims, paid claims, outstanding claims', **P)
    dtext('ls17-s7-U2759-14.12.2021', r'District-Wise Number of farmer applications enrolled', r'MAHARASHTRA TOTAL', 'PMFBY',
          [(Y, '2020-21', 'FE', kn)], note='as on 3 Dec 2021', **P)
    dtext('ls17-s11-U4571-28.03.2023', r'Kharif 2021 Ahmadnagar', r'Rabi 2021 Ahmadnagar', 'PMFBY', [(K, '2021-22', 'FE', n)], note='as on 28 Feb 2023', **P)
    dtext('ls17-s11-U4571-28.03.2023', r'Rabi 2021 Ahmadnagar', r'Annexure-II', 'PMFBY', [(R, '2021-22', 'FE', n)], note='as on 28 Feb 2023', **P)
    dtext('ls17-s14-U1542-12.12.2023', r'District-wide details of number of Farmers beneficiaries', r'\*{4,}', 'PMFBY',
          ys(['2018-19', '2019-20', '2020-21', '2021-22', '2022-23'], [('FB', ln)]), trim=True, **P)
    dtext('ls17-s11-U3275-21.03.2023', r'Annexure-III State-wise details of number beneficiary farmer applications enrolled', r'\*{4,}|Total \d', 'PMFBY',
          ys(['2020-21', '2021-22', '2022-23'], [('FE', n)]),
          note='two spellings of a district are added up (for example Beed and Bid); the column name says 2020-2011, read as 2020-21', merge=True, **P)
    dtext('rs-s268-U1474-315649', r'Annexure District-wise details of Applications Rejected', r'\*{4,}', 'PMFBY',
          [(K, '2024-25', 'RJ', n), (R, '2024-25', 'RJ', n)], note='applications rejected by the State after field checks', **P)
    # typed from sentences and one small table
    A, B = 'ls17-s15-U485-06.02.2024', 'rs-s263-U5-302603'
    fact(A, 'PF', 'rc', 904.02, '2022-23', note='sentence on page 1, as on 31 Dec 2023')
    fact(A, 'CR', 'rc', 3842.66, '2022-23', note='sentence on page 1, as on 31 Dec 2023')
    fact(A, 'CP', 'rc', 3500.23, '2022-23', note='sentence on page 1, as on 31 Dec 2023')
    fact(A, 'FB', 'ln', 62.75, '2022-23', note='sentence on page 1, as on 31 Dec 2023')
    fact(B, 'FE', 'ln', 846.52, '2016-17 to 2022-23', 'cumulative', note='sentence on page 1')
    fact(B, 'PF', 'rc', 5176.70, '2016-17 to 2022-23', 'cumulative', note='sentence on page 1')
    fact(B, 'CP', 'rc', 27989.75, '2016-17 to 2022-23', 'cumulative', note='sentence on page 1')
    fact(B, 'FB', 'ln', 407.99, '2016-17 to 2022-23', 'cumulative', note='sentence on page 1')
    C = 'rs-s270-S86-321144'
    fact(C, 'CR', 'rc', 3660.92, '2021-22', 'kharif', note='sentence on page 1: claims worked out for Kharif 2021')
    fact(C, 'CP', 'rc', 3660.86, '2021-22', 'kharif', note='sentence on page 1: disbursed for Kharif 2021')
    fact(C, 'FB', 'ln', 64, '2021-22', 'kharif', note='sentence on page 1: about 64 lakh applications')
    fact(C, 'CP', 'rc', 45449.17, '2016-17 to 2025-26 (to Feb 2026)', 'cumulative', note='sentence on page 1')
    fact(C, 'FB', 'ln', 624, '2016-17 to 2025-26 (to Feb 2026)', 'cumulative', note='sentence on page 1: about 624 lakh applications')
    fact(C, 'CP', 'rc', 571.01, '2021-22', 'kharif', scope='district', dist='Parbhani', note='soybean claims only, Kharif 2021')
    fact(C, 'FB', 'ln', 2.98, '2021-22', 'kharif', scope='district', dist='Parbhani', note='soybean claims only, Kharif 2021')
    fact('rs-s269-U681-318433', 'FE', 'ln', 93.81, '2025-26', 'kharif', note='sentence on page 1: Kharif 2025 applications enrolled')
    fact('rs-s269-U681-318433', 'PU', 'rc', 1866.22, '2025-26', 'kharif', note='sentence on page 1: premium subsidy, shared 50:50 by Centre and State')
    D = 'ls18-s5-U383-22.07.2025'
    for yy, a, b in (('2022-23', 107, 76), ('2023-24', 242, 132)):
        fact(D, 'FE', 'ln', a, yy, note='table on page 1, rounded to a lakh', scheme='PMFBY+RWBCIS')
        fact(D, 'FB', 'ln', b, yy, note='table on page 1, rounded to a lakh; farmer applications that got claims', scheme='PMFBY+RWBCIS')
    E = 'ls18-s6-U2755-16.12.2025'
    for s_, yy, fe, cp, cn, fb in (('kharif', '2023-24', 341283, 211.10, 0.43, 106083), ('rabi', '2023-24', 9362, 2.07, 0.01, 1489),
                                   ('kharif', '2024-25', 338464, 45.64, 0.17, 56184), ('rabi', '2024-25', 19445, 1.17, 0.01, 973)):
        for code, u, v in (('FE', 'n', fe), ('CP', 'rc', cp), ('CN', 'rc', cn), ('FB', 'n', fb)):
            fact(E, code, u, v, yy, s_, scheme='PMFBY+RWBCIS', scope='district', dist='Chandrapur', note='table on page 1')


def main():
    recipes()
    with open(os.path.join(RAW, 'parl_rows.tsv'), 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['scope', 'district', 'year', 'season', 'scheme', 'item', 'value', 'unit', 'question_id', 'source_url', 'source_date', 'note'])
        w.writerows(OUT)
    open(os.path.join(RAW, 'parl_log.txt'), 'w').write('\n'.join(LOG) + '\n')
    print(len(OUT), 'values;', len(LOG), 'log lines (raw/parl_log.txt)')


if __name__ == '__main__':
    main()
