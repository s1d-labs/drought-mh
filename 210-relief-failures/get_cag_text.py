"""Step 1. Text of every CAG part on Maharashtra.
The PDFs are in the lab bucket cag-reports (pdf/<report number>/<16 hex>.pdf). For each file: sha1 of the bytes,
pdftotext; if the PDF has no text layer, the OCR text of doc-ocr-cag with the same sha1 (index in/cag-ocr-index.tsv).
Writes raw/cag-text/<report>_<file>.txt and raw/cag_files.tsv (report, file, sha1, pages, chars, source).
Skips files already done. Scratch PDFs go to /tmp/claude-1001/drought-210/pdf and are deleted at once."""
import csv, gzip, hashlib, os, subprocess, sys
H = os.path.expanduser('~/drought-mh/210-relief-failures')
RC = ['rclone', '--config', os.path.expanduser('~/.config/s1d/team-buckets.conf')]
TMP = '/tmp/claude-1001/drought-210/pdf'
os.makedirs(TMP, exist_ok=True); os.makedirs(H + '/raw/cag-text', exist_ok=True)
parts = list(csv.DictReader(open(H + '/in/cag-maharashtra-parts.tsv'), delimiter='\t'))
ocr = {r['sha1']: r for r in csv.DictReader(open(H + '/in/cag-ocr-index.tsv'), delimiter='\t')}
ids = sorted({p['record_id'].split('-')[1] for p in parts}, key=int)
log = H + '/raw/cag_files.tsv'
done = set()
if os.path.exists(log):
    done = {(l.split('\t')[0], l.split('\t')[1]) for l in open(log)}
out = open(log, 'a')
for rid in ids:
    files = subprocess.run(RC + ['lsf', f'lab:cag-reports/pdf/{rid}/'], capture_output=True, text=True, check=True).stdout.split()
    for f in files:
        if (rid, f) in done: continue
        p = f'{TMP}/{rid}_{f}'
        subprocess.run(RC + ['copyto', f'lab:cag-reports/pdf/{rid}/{f}', p], check=True)
        sha = hashlib.sha1(open(p, 'rb').read()).hexdigest()
        t = subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True).stdout
        pages = t.count('\f')
        src = 'pdftotext'
        if len(t.strip()) < 300 * max(pages, 1) * 0.3 and sha in ocr:
            t = subprocess.run(' '.join(RC) + f" cat lab:doc-ocr-cag/{ocr[sha]['file']} | gunzip", shell=True, capture_output=True, text=True).stdout
            src = 'doc-ocr-cag'
        elif len(t.strip()) < 300 * max(pages, 1) * 0.3:
            src = 'none'; os.makedirs(H + '/raw/ocr-needed', exist_ok=True)
            os.replace(p, f'{H}/raw/ocr-needed/{rid}_{f}')
        open(f'{H}/raw/cag-text/{rid}_{f[:-4]}.txt', 'w').write(t)
        if os.path.exists(p): os.remove(p)
        out.write(f'{rid}\t{f}\t{sha}\t{pages}\t{len(t)}\t{src}\n'); out.flush()
n = sum(1 for _ in open(log))
print('files', n); assert n >= 770, n
