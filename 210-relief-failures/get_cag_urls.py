"""Step 6. Link each cited bucket file (lab:cag-reports/pdf/<report>/<file>.pdf) to its public address on CAG's file host.
The link is the file size: HEAD each part address of the report (one thread, 2 s apart, normal browser agent) and match
Content-Length to the size in the bucket. Writes raw/cag_urls.tsv (report, file prefix, url, bytes). Skips pairs done."""
import csv, os, subprocess, sys, time, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cag_rows
H = os.path.expanduser('~/drought-mh/210-relief-failures')
RC = ['rclone', '--config', os.path.expanduser('~/.config/s1d/team-buckets.conf')]
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'}
need = sorted({(r[0], r[1]) for r in cag_rows.ROWS})
out = H + '/raw/cag_urls.tsv'
have = {tuple(l.split('\t')[:2]) for l in open(out)} if os.path.exists(out) else set()
parts = list(csv.DictReader(open(H + '/in/cag-maharashtra-parts.tsv'), delimiter='\t'))
sess = requests.Session(); sess.headers.update(UA); n = 0
for rid in sorted({r for r, _ in need}, key=int):
    todo = [(r, f) for r, f in need if r == rid and (r, f) not in have]
    if not todo: continue
    lines = subprocess.run(RC + ['lsl', f'lab:cag-reports/pdf/{rid}/'], capture_output=True, text=True, check=True).stdout.split('\n')
    size = {}
    for l in lines:
        if l.strip(): a = l.split(); size[a[-1][:-4]] = int(a[0])
    urls = list(dict.fromkeys(p['url'] for p in parts if p['record_id'] == 'report-' + rid))
    for r, f in todo:
        full = [k for k in size if k.startswith(f)]; assert len(full) == 1, (r, f, full)
        want = size[full[0]]; found = None
        for u in urls:
            if n: time.sleep(2)
            n += 1
            resp = sess.head(u, timeout=60, allow_redirects=True)
            if int(resp.headers.get('content-length', -1)) == want: found = u; break
        assert found, ('no url with size', rid, f, want)
        open(out, 'a').write(f'{rid}\t{f}\t{found}\t{want}\n')
print('head requests', n)
