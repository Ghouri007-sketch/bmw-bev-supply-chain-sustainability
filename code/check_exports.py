"""Read-only validation of all project CSV exports, including diagnostic runs."""
from pathlib import Path
import csv
D=Path(__file__).resolve().parents[1]/'data'
files=sorted(D.rglob('*.csv'))
errors=[]
for path in files:
    with path.open(encoding='utf-8',newline='') as h:
        records=csv.reader(h)
        head=next(records,[])
        if not head:errors.append((path.name,1))
        for line,row in enumerate(records,2):
            if len(row)!=len(head) or any(x.strip().lower() in ('','nan','null','none','inf','-inf') for x in row):
                errors.append((path.name,line))
if errors or not files:raise SystemExit(f'Check CSVs {errors[:20]}')
print(f'Read-only check passed for {len(files)} CSVs.')
