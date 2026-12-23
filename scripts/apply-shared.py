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

# Static discovery and validation, applied to the published artifact.
import json, html, os
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET
base='https://kramos-dev.github.io/Clean-Pest-Costa-Rica/'
root=Path('.')
pages=[]
for p in sorted(root.rglob('*.html')):
    if any(part.startswith('.') for part in p.parts) or p.name=='404.html': continue
    s=p.read_text(encoding='utf-8')
    rel=p.as_posix()
    url=base+(rel[:-10] if rel.endswith('index.html') else rel)
    if not re.search(r'<link\b[^>]*rel=["\']canonical["\']',s,re.I):
        s=re.sub(r'</head>',f'<link rel="canonical" href="{url}"></head>',s,count=1,flags=re.I)
    if '</head>' not in s.lower(): raise ValueError(f'Missing head: {p}')
    if not re.search(r'<meta\b[^>]*property=["\']og:image["\']',s,re.I):
        s=re.sub(r'</head>',f'<meta property="og:image" content="{base}assets/clean-live-logo.png"></head>',s,count=1,flags=re.I)
    prefix='../'*(len(p.parts)-1)
    if 'analytics.js' not in s:
        s=re.sub(r'</body>',f'<script defer src="{prefix}analytics.js"></script></body>',s,count=1,flags=re.I)
    for m in re.finditer(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',s,re.I|re.S):
        json.loads(m.group(1))
    if rel=='index.html':
        entity={"@context":"https://schema.org","@graph":[{"@type":"Organization","@id":base+"#organization","name":"Clean Pest Costa Rica","url":base,"logo":base+"assets/clean-live-logo.png","telephone":"+50663026080","areaServed":{"@type":"Country","name":"Costa Rica"}},{"@type":"WebSite","@id":base+"#website","url":base,"name":"Clean Pest Costa Rica","publisher":{"@id":base+"#organization"},"inLanguage":"es-CR"}]}
        s=re.sub(r'</head>',lambda m:'<script type="application/ld+json">'+json.dumps(entity,ensure_ascii=False)+'</script></head>',s,count=1,flags=re.I)
    p.write_text(s,encoding='utf-8')
    if not re.search(r'<meta\b[^>]*name=["\']robots["\'][^>]*noindex',s,re.I): pages.append(url)
ns='http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('',ns)
tree=ET.Element('{'+ns+'}urlset')
for url in sorted(set(pages)):
    ET.SubElement(ET.SubElement(tree,'{'+ns+'}url'),'{'+ns+'}loc').text=url
ET.ElementTree(tree).write('sitemap.xml',encoding='utf-8',xml_declaration=True)
Path('analytics-config.js').write_text('window.CLEAN_PEST_GA4_ID='+json.dumps(os.getenv('GA4_MEASUREMENT_ID',''))+';\n',encoding='utf-8')
print(f'Sitemap generated: {len(set(pages))} URLs; JSON-LD parsed.')
