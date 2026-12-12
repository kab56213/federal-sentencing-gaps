"""Download the US Sentencing Commission FY2025 individual datafile and keep the 37 columns used.
The zip is ~21 MB; the CSV inside is ~1.5 GB with ~22,000 columns, so it is streamed row by row.
Run from the repo root: python code/extract_data.py
"""
import csv, io, os, urllib.request, zipfile

URL = 'https://www.ussc.gov/sites/default/files/zip/opafy25nid_csv.zip'
COLS = ['DISTRICT', 'CIRCDIST', 'POOFFICE', 'SENTTCAP', 'SENSPCAP', 'SENTTOT', 'GLMIN', 'GLMAX', 'XMINSOR', 'XMAXSOR',
        'XFOLSOR', 'XCRHISSR', 'CRIMPTS', 'OFFGUIDE', 'NEWRACE', 'MONSEX', 'AGE', 'NEWCIT', 'NEWEDUC', 'DISPOSIT', 'SENTIMP',
        'STATMIN', 'SAFE', 'WEAPON', 'NOCOUNTS', 'PRISDUM', 'CAROFFAP', 'DRUGMIN', 'NUMDEPEN', 'QUARTER', 'SENTRNGE', 'INOUT',
        'CASETYPE', 'ACCAP', 'IS924C', 'TYPEMONY', 'AMTTOTAL']
os.makedirs('data', exist_ok=True)
zpath = 'data/opafy25nid_csv.zip'
if not os.path.exists(zpath):
    urllib.request.urlretrieve(URL, zpath)
csv.field_size_limit(10**9)
with zipfile.ZipFile(zpath) as z, z.open(z.namelist()[0]) as raw, open('data/ussc_fy2025_selected.csv', 'w', newline='') as out:
    rd = csv.reader(io.TextIOWrapper(raw, encoding='latin-1', newline=''))
    hdr = next(rd); idx = [hdr.index(c) for c in COLS]
    w = csv.writer(out); w.writerow(COLS); n = 0
    for row in rd:
        w.writerow([row[i].strip() for i in idx]); n += 1
print(f'wrote {n} rows to data/ussc_fy2025_selected.csv')