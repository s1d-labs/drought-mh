"""Route 2: answer PDFs on sansad.in for the answers whose text points to an annexure that the text lacks.

One thread, 2.5 seconds between requests, files already in raw/pdf/ are skipped. Text of each PDF goes to
raw/pdf_text/<question id>.txt (pdfplumber). A PDF with no text layer goes to raw/ocr-needed/ (no OCR here).
Run again: only new files are fetched.
"""
import time, shutil, sys
import requests, pdfplumber
from common import *

# answers that name Maharashtra (state or district) in an insurance question and point to an annexure that the text lacks
WANT = '''ls16-s9-U1400-26.07.2016 ls17-s1-S328-16.07.2019 ls17-s2-U353-19.11.2019 ls17-s2-U314-19.11.2019 ls17-s2-U3657-10.12.2019
ls17-s3-U1403-11.02.2020 ls17-s4-U407-15.09.2020 ls17-s5-U23-02.02.2021 ls17-s6-S201-03.08.2021 ls17-s7-U2759-14.12.2021
ls17-s8-U1102-08.02.2022 ls17-s8-U993-08.02.2022 ls17-s10-S194-20.12.2022 ls17-s10-S195-20.12.2022 ls17-s11-S194-14.03.2023
ls17-s11-U3275-21.03.2023 ls17-s11-U4569-28.03.2023 ls17-s11-U4571-28.03.2023 ls17-s14-U327-05.12.2023 ls17-s14-U1542-12.12.2023
ls17-s15-U485-06.02.2024 rs-s263-U5-302603 rs-s268-U1474-315649 rs-s269-U681-318433 rs-s270-S86-321144 ls18-s5-U383-22.07.2025
ls18-s6-U2755-16.12.2025'''.split()
PDF = os.path.join(RAW, 'pdf'); TXT = os.path.join(RAW, 'pdf_text'); OCR = os.path.join(RAW, 'ocr-needed')
for d in (PDF, TXT, OCR):
    os.makedirs(d, exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
LOGF = os.path.join(RAW, 'pdf_fetch.log')


def fetch(q):
    dest = os.path.join(PDF, q['id'] + '.pdf')
    if os.path.exists(dest):
        return False
    r = requests.get(q['pdf'], headers={'User-Agent': UA}, timeout=60)
    with open(LOGF, 'a') as f:
        f.write(f"{time.strftime('%F %T')} {r.status_code} {len(r.content)} {q['pdf']}\n")
    if r.status_code == 200 and r.content[:4] == b'%PDF':
        open(dest, 'wb').write(r.content)
    return True


def extract(qid):
    src = os.path.join(PDF, qid + '.pdf')
    if not os.path.exists(src):
        return
    out = os.path.join(TXT, qid + '.txt')
    if os.path.exists(out):
        return
    with pdfplumber.open(src) as pdf:
        pages = [p.extract_text() or '' for p in pdf.pages]
    if sum(len(p) for p in pages) < 200 * max(1, len(pages)) // 4:  # little text per page: a scan
        shutil.copy(src, os.path.join(OCR, qid + '.pdf'))
    open(out, 'w').write('\n\f\n'.join(pages))


def main():
    Q = {q['id']: q for q in rows(QUESTIONS)}
    asked = 0
    for qid in WANT:
        assert qid in Q and Q[qid]['pdf'].startswith('https://sansad.in/'), qid
        if '.pdf' not in Q[qid]['pdf']:
            continue  # .doc and .docx answers: manual step
        if fetch(Q[qid]):
            asked += 1
            time.sleep(2.5)
        extract(qid)
    print('requests sent:', asked)


if __name__ == '__main__':
    main()
