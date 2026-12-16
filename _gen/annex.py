# Genera páginas anexas de un municipio (p. ej. /subirats/sant-pau-d-ordal/) a partir de _gen/annex/<slug>.json
# Uso: python3 _gen/annex.py [slug ...]   (sin argumentos: todos los anexos)
# Fotos: python3 _gen/photos.py <slug> _gen/annex/<slug>.json
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from build import E, T, tr, biz, FO, FC, CSS, GEN, ROOT, WWP

def biz7(line):
    f = line.split('|')
    return '|'.join(f[:7])

def page(A):
    s, par, n = A['slug'], A['parent'], A['name']
    P = json.load(open(f'{GEN}/towns/{par}.json')); pn = P['name']
    url = f'/{par}/{s}/'
    img = json.load(open(f'{GEN}/annex/{s}.img.json'))
    facts = ''.join(f'<div class="fact"><b>{E(x["v"])}</b><span data-t="{T(x["l"])}"></span></div>' for x in A.get('facts', []))
    hist = ''.join(f'<div class="mblk"><h3 class="sub" data-t="{T(x["t"])}"></h3><p data-t="{T(x["p"])}"></p></div>' for x in A['hist'])
    sights = ''.join(f'<figure class="sight"><img src="/img/{s}/{x["key"]}.jpg" alt="{E(x["name"]["es"], quote=True)}" loading="lazy" width="800" height="560"><figcaption><h4 data-t="{T(x["name"])}"></h4><p data-t="{T(x["d"])}"></p></figcaption></figure>' for x in A['sights'])
    more = ''.join(f'<div class="mblk"><h3 class="sub" data-t="{T(x["t"])}"></h3><p data-t="{T(x["p"])}"></p></div>' for x in A.get('more', []))
    fies = ''.join(f'<div class="fcard"><b data-t="{T(x["t"])}"></b><p data-t="{T(x["p"])}"></p></div>' for x in A.get('fiestas', []))
    rows = [l.strip() for l in open(f'{GEN}/dir/{par}.txt', encoding='utf-8') if A['biz_match'] in l]
    rows.sort(key=lambda l: -int(l.split('|')[6] or 0))
    bizh = ''.join(biz(biz7(l)) for l in rows)
    wines = [w for w, x in WWP['wineries'].items() if w in WWP['towns'].get(par, {}).get('w', []) and A['biz_match'] in ' '.join(x)]
    src = ' · '.join(f'<a href="{E(u, quote=True)}" target="_blank" rel="noopener">{E(t)}</a>' for t, u in A.get('src', []))
    credits = ' · '.join(f'<a href="{E(m["page"], quote=True)}" target="_blank" rel="noopener">{E(m["artist"] or "Wikimedia Commons")}</a> ({E(m["lic"])})' for m in img.values())
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'TouristDestination', 'name': n, 'url': f'https://penedes.si{url}',
                     'description': A['intro']['es'], 'image': f'https://penedes.si/img/{s}/hero.jpg',
                     'containedInPlace': {'@type': 'AdministrativeArea', 'name': f'{pn}, Alt Penedès, Barcelona, España'}}, ensure_ascii=False).replace('</', '<\\/')
    wwp = ''
    if 'albet-i-noya' in WWP['towns'].get(par, {}).get('w', []):
        u = 'https://worldwinepedia.com/es/bodegas/albet-i-noya/|https://worldwinepedia.com/es/bodegas/albet-i-noya/|https://worldwinepedia.com/en/wineries/albet-i-noya/'
        wwp = f'<a class="pill alt" href="{u.split("|")[0]}" data-u="{u}" target="_blank" rel="noopener">Albet i Noya · WorldWinePedia ↗</a>'
    return f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(n)} ({E(pn)}): historia, monumentos, esperanto y préssec d'Ordal · Penedès Sí</title><meta name="description" content="{E(A["intro"]["es"])}">
<link rel="icon" href="/{par}/logo.svg"><link rel="canonical" href="https://penedes.si{url}"><meta property="og:title" content="{E(n)} · Penedès Sí"><meta property="og:image" content="https://penedes.si/img/{s}/hero.jpg"><script type="application/ld+json">{ld}</script>
<style>{CSS}.facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:22px 0 0}}.fact{{background:#fff;border:1px solid #e7dccf;border-radius:14px;padding:14px 16px}}.fact b{{display:block;font-size:1.6rem;color:#5a1530}}.fact span{{color:#555;font-size:.92rem}}.hist2 .mblk{{margin:0 0 22px}}.hist2 .mblk p{{line-height:1.7}}</style>
<header class="wrap"><a class="brand" href="/">Penedès <b>Sí</b></a><nav><a href="#historia" data-t="Historia|Història|History"></a><a href="#ver" data-t="Qué ver|Què veure|Sights"></a><a href="#fiestas" data-t="Fiestas|Festes|Festivals"></a><a href="#comer" data-t="Comer y dormir|Menjar i dormir|Eat & stay"></a><a href="/{par}/" data-t="{tr(pn, pn, pn)}"></a></nav><select id="lang" aria-label="Idioma"><option>ES</option><option>CA</option><option>EN</option></select></header>
<main><div class="hero" style="background-image:linear-gradient(90deg,#2a1424cc,#2a142455 55%,#0000),url(/img/{s}/hero.jpg)"><div class="wrap">
<div class="tag"><a href="/" data-t="Penedès|Penedès|Penedès"></a> / <a href="/{par}/">{E(pn)}</a></div>
<h1>{E(n)}</h1><p data-t="{T(A["intro"])}"></p></div></div>
<section class="wrap"><div class="facts">{facts}</div></section>
<section class="wrap two" id="historia"><div><div class="tag" data-t="Historia|Història|History"></div><h2 data-t="{tr("La historia de " + n, "La història de " + n, "The story of " + n)}"></h2></div><div class="hist2">{hist}</div></section>
<section class="wrap" id="ver"><div class="tag" data-t="Monumentos y rincones|Monuments i racons|Monuments and corners"></div><h2 data-t="{tr("Qué ver en " + n, "Què veure a " + n, "What to see in " + n)}"></h2><div class="sights">{sights}</div></section>
<section class="wrap more2">{more}</section>
<section class="wrap" id="fiestas"><div class="tag" data-t="Calendario|Calendari|Calendar"></div><h2 data-t="{tr("Fiestas y tradiciones", "Festes i tradicions", "Festivals and traditions")}"></h2><div class="fgrid">{fies}</div></section>
<section class="band" id="comer"><div class="wrap"><div class="tag" data-t="{tr("Los mejor valorados", "Els més ben valorats", "Top rated")}"></div><h2 data-t="{tr("Comer, dormir y bodegas en " + n, "Menjar, dormir i cellers a " + n, "Eat, stay and wineries in " + n)}"></h2><div class="list">{bizh}</div>
<p class="muted" data-t="{tr("Valoraciones y número de opiniones de Google Maps.", "Valoracions i nombre d’opinions de Google Maps.", "Ratings and review counts from Google Maps.")}"></p></div></section>
<section class="wrap row more">{wwp}<a class="pill" href="/{par}/" data-t="{tr("← Volver a " + pn, "← Tornar a " + pn, "← Back to " + pn)}"></a><a class="pill alt" href="/{par}/directorio/" data-t="{tr("Directorio de " + pn, "Directori de " + pn, pn + " directory")}"></a></section>
<section class="wrap"><p class="muted"><span data-t="Fuentes|Fonts|Sources"></span>: {src}</p></section></main>
{FO}<small><span data-t="Fotos|Fotos|Photos"></span>: {credits}</small>{FC}
<script>
let l=Math.max(0,['es','ca','en'].indexOf(new URLSearchParams(location.search).get('lang')||localStorage.ml||'es'))
const t=s=>s.split('|')[l]
function translate(){{document.documentElement.lang=['es','ca','en'][l];document.querySelectorAll('[data-t]').forEach(x=>x.textContent=t(x.dataset.t));document.querySelectorAll('[data-u]').forEach(x=>x.href=t(x.dataset.u));document.getElementById('lang').selectedIndex=l;localStorage.ml=['es','ca','en'][l]}}
document.getElementById('lang').onchange=e=>{{l=e.target.selectedIndex;translate()}}
translate()
</script><script src="/lang.js"></script></html>'''

if __name__ == '__main__':
    args = sys.argv[1:] or [os.path.basename(p)[:-5] for p in glob.glob(f'{GEN}/annex/*.json') if not p.endswith('.img.json')]
    for s in args:
        A = json.load(open(f'{GEN}/annex/{s}.json'))
        out = f'{ROOT}/{A["parent"]}/{s}'
        os.makedirs(out, exist_ok=True)
        open(f'{out}/index.html', 'w').write(page(A))
        print('ok', f'/{A["parent"]}/{s}/')
