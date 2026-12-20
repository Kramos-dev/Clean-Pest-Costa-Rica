from pathlib import Path
import re
count=0
for p in Path('.').rglob('*.html'):
    if any(part.startswith('.') for part in p.parts): continue
    s=p.read_text(encoding='utf-8')
    if 'site-shared.js' not in s:
        prefix='../'*(len(p.parts)-1)
        s,n=re.subn(r'</body>',lambda m:f'<script src="{prefix}site-shared.js"></script></body>',s,count=1,flags=re.I)
        if n!=1: raise ValueError(f'Missing body: {p}')
        p.write_text(s,encoding='utf-8')
    count+=1
print(f'Shared footer and contact applied to {count} HTML pages')
