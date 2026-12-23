from pathlib import Path
import re
count=0
for p in Path('.').rglob('*.html'):
    if any(part.startswith('.') for part in p.parts) or p.name=='404.html': continue
    s=p.read_text(encoding='utf-8')
    if not re.search(r'</body\s*>',s,re.I):
        s=re.sub(r'</html\s*>', '', s, flags=re.I).rstrip()+'</body></html>'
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

# Add crawlable local navigation and practical answers to existing territory pages.
for p in sorted(root.rglob('index.html')):
    rel=p.as_posix()
    if not rel.startswith(('zonas/','provincias/')): continue
    s=p.read_text(encoding='utf-8')
    if 'local-contact-guide' in s: continue
    h=re.search(r'<h1[^>]*>(.*?)</h1>',s,re.I|re.S)
    if not h or not re.search(r'</main>',s,re.I): continue
    title=html.unescape(re.sub('<[^>]+>','',h.group(1))).strip()
    prefix='../'*(len(p.parts)-1)
    section=f'<section id="local-contact-guide" aria-label="Información para solicitar servicio"><h2>Cómo solicitar una evaluación de plagas</h2><p>Para consultar {html.escape(title.lower())}, indica el distrito, tipo de inmueble, señales observadas y si existen niños, mascotas o áreas de preparación de alimentos. La disponibilidad y el costo de desplazamiento se confirman antes de reservar.</p><h3>Qué debe incluir la propuesta técnica</h3><p>Identificación de la plaga, alcance del tratamiento, instrucciones de preparación y reingreso, medidas preventivas y condiciones de seguimiento. Solicita confirmar los permisos aplicables y el responsable técnico antes de contratar.</p><p><a href="{prefix}servicios/">Ver tratamientos por plaga</a> · <a href="{prefix}cobertura/">Consultar otras zonas</a> · <a href="{prefix}nosotros/">Conocer la empresa</a> · <a href="{prefix}privacidad.html">Privacidad</a></p></section>'
    s=re.sub(r'</main>',lambda m:section+m.group(),s,count=1,flags=re.I)
    p.write_text(s,encoding='utf-8')
