# Versiones lingüísticas con URL propia: /ca/... y /en/..., con hreflang, canonical y texto ya escrito en el HTML.
# Se ejecuta al final, después de todos los generadores. Es idempotente: vuelve a crear /ca/ y /en/ desde las páginas en castellano.
# Uso: python3 _gen/i18n.py
import os, re, glob, shutil, html
GEN = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(GEN)
SITE = 'https://penedes.si'
LANGS = ['es', 'ca', 'en']
import json
NAMES = {os.path.basename(f)[:-5]: json.load(open(f))['name'] for f in glob.glob(f'{GEN}/towns/*.json') if not f.endswith('.img.json')}
TT = {1: ('{n} (Penedès): què veure, on menjar i on dormir', '{h}, {n} (Penedès): adreça, telèfon i com arribar-hi'),
      2: ('{n} (Penedès): things to do, where to eat and stay', '{h}, {n} (Penedès): address, phone and directions')}
SKIP_DIRS = {'_gen', 'ca', 'en', 'img', '.git', 'node_modules'}
ASSET = re.compile(r'\.(jpg|jpeg|png|webp|svg|gif|pdf|xml|js|css|json|txt|ico|woff2?)$', re.I)
LS = "new URLSearchParams(location.search).get('lang')||localStorage.ml||'es'"
EMPTY = re.compile(r'(<(\w+)\b[^>]*?\sdata-t="([^"]*)"[^>]*>)[^<]*(</\2>)')
HREF = re.compile(r'(\s(?:href|action)=")(/[^"]*)(")')

def pages():
    for d, ds, fs in os.walk(ROOT):
        rel = os.path.relpath(d, ROOT)
        top = rel.split(os.sep)[0]
        if top in SKIP_DIRS: ds[:] = []; continue
        ds[:] = [x for x in ds if x not in SKIP_DIRS]
        if 'index.html' in fs:
            yield '/' if rel == '.' else '/' + rel.replace(os.sep, '/') + '/'

def seg(v, i):
    p = v.split('|')
    return p[i] if len(p) == 3 else p[0]

def strip(s):  # quita lo que añadimos en una pasada anterior
    s = re.sub(r'<!--hl-->.*?<!--/hl-->', '', s, flags=re.S)
    return s

def first_t(s, pat, i):
    m = re.search(pat, s)
    return html.unescape(seg(m.group(1), i)) if m else ''

def variant(s, path, i):
    lg = LANGS[i]; pfx = '' if i == 0 else '/' + lg
    url = SITE + pfx + path
    s = strip(s)
    # texto de cada elemento vacío con data-t
    s = EMPTY.sub(lambda m: m.group(1) + seg(m.group(3), i) + m.group(4), s)
    s = re.sub(r'<html lang="\w+">', f'<html lang="{lg}">', s, count=1)
    s = s.replace(LS, "['es','ca','en'][self.PL||0]")
    s = s.replace('let l=0,f=0', 'let l=self.PL||0,f=0', 1)
    if 'self.PFX||' not in s: s = s.replace("location.href='/'+PAGES[", "location.href=(self.PFX||'')+'/'+PAGES[").replace("'/'+PAGES[n]+'/?lang='", "(self.PFX||'')+'/'+PAGES[n]+'/?lang='")
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE + ("" if k == 0 else "/" + l) + path}">' for k, l in enumerate(LANGS))
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE + path}">'
    head = f'<!--hl--><script>self.PL={i};self.PFX="{pfx}"</script>{alts}<!--/hl-->'
    s = re.sub(r'<link rel="canonical" href="[^"]*">', lambda m: f'<link rel="canonical" href="{url}">' + head, s, count=1)
    if '<!--hl-->' not in s: s = s.replace('</head>', head + '</head>', 1) if '</head>' in s else s.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + head, 1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, s, count=1)
    s = re.sub(r'(<meta property="og:locale" content=")[^"]*', lambda m: m.group(1) + {'es': 'es_ES', 'ca': 'ca_ES', 'en': 'en_GB'}[lg], s, count=1)
    if i:
        # título y descripción en el idioma: h1 + marca, y la entradilla
        h1 = first_t(s, r'<h1[^>]*\sdata-t="([^"]*)"', i)
        parts = path.strip('/').split('/')
        if not h1 and parts[0] in NAMES:
            m = re.search(r'<h1[^>]*>([^<]*)', s); h = html.unescape(m.group(1)) if m else ''
            if len(parts) == 1: h1 = TT[i][0].format(n=NAMES[parts[0]])
            elif len(parts) == 3 and parts[1] == 'directorio' and h: h1 = TT[i][1].format(h=h, n=NAMES[parts[0]])
            elif h: h1 = h
        if path == '/': h1 = ['', 'Penedès Sí · Guia dels 41 municipis de l’Alt i el Baix Penedès', 'Penedès Sí · Guide to the 41 towns of the Alt and Baix Penedès'][i]
        if h1:
            s = re.sub(r'<title>[^<]*</title>', lambda m: (f'<title>{html.escape(h1, False)}</title>' if path == '/' else f'<title>{html.escape(h1, False)} · Penedès Sí</title>'), s, count=1)
            s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(h1), s, count=1)
        lead = first_t(s, r'class="(?:lead|intro)"[^>]*\sdata-t="([^"]*)"', i) or first_t(s, r'<p[^>]*\sdata-t="([^"]{60,})"', i)
        if lead:
            d = lead if len(lead) <= 158 else lead[:155].rsplit(' ', 1)[0].rstrip(',;:') + '…'
            s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(d), s, count=1)
            s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(d), s, count=1)
        # enlaces internos a la misma versión de idioma
        def fix(m):
            u = m.group(2)
            if u.startswith('//') or ASSET.search(u.split('#')[0].split('?')[0]) or u.startswith(('/img/', '/ca/', '/en/')): return m.group(0)
            u = re.sub(r'([?&])lang=(es|ca|en)&?', r'\1', u).replace('?#', '#').rstrip('?&')
            return m.group(1) + pfx + u + m.group(3)
        s = HREF.sub(fix, s)
    return s

def run():
    for l in LANGS[1:]:
        shutil.rmtree(f'{ROOT}/{l}', ignore_errors=True)
    n = 0
    for path in pages():
        f = ROOT + path + 'index.html'
        src = open(f, encoding='utf-8').read()
        open(f, 'w', encoding='utf-8').write(variant(src, path, 0))
        for i in (1, 2):
            out = f'{ROOT}/{LANGS[i]}{path}'
            os.makedirs(out, exist_ok=True)
            open(out + 'index.html', 'w', encoding='utf-8').write(variant(src, path, i))
        n += 1
    # sitemap con las tres versiones
    sm = f'{ROOT}/sitemap.xml'
    if os.path.exists(sm):
        s = open(sm).read()
        locs = [u for u in re.findall(r'<loc>([^<]*)</loc>', s) if not re.match(SITE + r'/(ca|en)/', u)]
        def ent(u):
            p = u[len(SITE):] or '/'
            al = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE + ("" if k == 0 else "/" + l) + p}"/>' for k, l in enumerate(LANGS))
            return ''.join(f'<url><loc>{SITE + ("" if k == 0 else "/" + l) + p}</loc>{al}</url>' for k, l in enumerate(LANGS))
        open(sm, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
                            + ''.join(ent(u) for u in locs) + '</urlset>\n')
    print('i18n', n, 'páginas x 3 idiomas')

if __name__ == '__main__':
    run()
