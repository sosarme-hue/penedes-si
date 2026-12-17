# Páginas del directorio: /<municipio>/directorio/ y una ficha por negocio
import os, html, json, urllib.parse, datetime
from dirdata import SECTIONS, TYPES
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from footer import FO, FC
E = html.escape
GEN = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(GEN)
CSS = open(f'{GEN}/town.css').read() + open(f'{GEN}/dir.css').read()
SEC = {k: (es, ca, en) for k, es, ca, en in SECTIONS}
MES = ('enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre',
       'gener febrer març abril maig juny juliol agost setembre octubre novembre desembre',
       'January February March April May June July August September October November December')

def tr(es, ca, en): return E(f'{es}|{ca}|{en}', quote=True)
def T3(t): return tr(*t)
def phone(p):
    d = p.replace('+34', '')
    return f'{d[:3]} {d[3:5]} {d[5:7]} {d[7:]}' if len(d) == 9 else p
def num(n, l): return f'{n:,}'.replace(',', '.' if l < 2 else ',')
def stamp():
    d = datetime.date.today()
    return '|'.join(f'{d.day} {MES[i].split()[d.month-1]} {d.year}' if i < 2 else f'{MES[2].split()[d.month-1]} {d.day}, {d.year}' for i in range(3))

SCRIPT = '''<script>
let l=Math.max(0,['es','ca','en'].indexOf(new URLSearchParams(location.search).get('lang')||localStorage.ml||'es'))
const t=s=>s.split('|')[l]
function translate(){document.documentElement.lang=['es','ca','en'][l];document.querySelectorAll('[data-t]').forEach(x=>x.textContent=t(x.dataset.t));document.querySelectorAll('[data-u]').forEach(x=>x.href=t(x.dataset.u));document.querySelectorAll('[data-p]').forEach(x=>x.placeholder=t(x.dataset.p));document.getElementById('lang').selectedIndex=l;localStorage.ml=['es','ca','en'][l];if(self.onlang)onlang()}
document.getElementById('lang').onchange=e=>{l=e.target.selectedIndex;translate()}
translate()
</script>'''

def shell(title, desc, slug, town, body, extra_js='', canon=''):
    return f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="https://penedes.si{canon}">
<link rel="icon" href="/{slug}/logo.svg"><style>{CSS}</style>
<header class="wrap"><a class="brand" href="/">Penedès <b>Sí</b></a><nav><a href="/{slug}/"><img src="/{slug}/logo.svg" alt="{E(town)} Sí" height="30" style="height:30px;width:auto;vertical-align:middle"></a><a href="/{slug}/#ver" data-t="Qué ver|Què veure|Sights"></a><a href="/{slug}/directorio/" data-t="Directorio|Directori|Directory"></a><a href="/{slug}/#agenda" data-t="Agenda|Agenda|What’s on"></a><a class="gai" href="https://guias.ai/?origen=penedes.si" data-t="Guias.ai · Para empresas|Guias.ai · Per a empreses|Guias.ai · For businesses"></a></nav><select id="lang" aria-label="Idioma"><option>ES</option><option>CA</option><option>EN</option></select></header>
<main>{body}</main>
{FO}<small data-t="{tr('Datos públicos de Google Maps (valoraciones y contacto). Si es tu negocio y algo no es correcto, escríbenos.','Dades públiques de Google Maps (valoracions i contacte). Si és el teu negoci i alguna cosa no és correcta, escriu-nos.','Public data from Google Maps (ratings and contact details). If this is your business and something is wrong, let us know.')}"></small>{FC}
{SCRIPT}{extra_js}<script src="/lang.js"></script></html>'''

def card(slug, x):
    return (f'<a class="dcard" href="/{slug}/directorio/{x["slug"]}/" data-s="{x["sec"]}" data-n="{E(x["name"].lower(), quote=True)} {E(" ".join(x["lab"]).lower(), quote=True)}">'
            f'<span class="r">★ {x["rating"]:.1f}<small>{x["votes"]:,}</small></span><span><b>{E(x["name"])}</b>'
            f'<small data-t="{T3(x["lab"])}"></small><small class="a">{E(x["addr"])}</small></span></a>')

WWPD=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','wwp.json')))
COM={t['name']:('Alt Penedès' if t.get('alt') else 'Baix Penedès') for t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','towns.json')))}
def _h(x): return sum(map(ord, x['name'])) % 3
def meta(x, town):
    es = x['lab'][0].lower(); r = f'{x["rating"]:.1f}'.replace('.', ',')
    for m in (f'{x["name"]}, {es} en {town} ({COM.get(town,"Penedès")}). Dirección, teléfono, valoración de {r} sobre 5 y cómo llegar.',
              f'{x["name"]}, {es} en {town}. Dirección, teléfono, valoración y cómo llegar.',
              f'{x["name"]} en {town}: dirección, teléfono y cómo llegar.'):
        if len(m) <= 158: return m
    return f'{x["name"][:120]} en {town}.'
def desc(x, town):
    es, ca, en = x['lab']; r = f'{x["rating"]:.1f}'; v = x['votes']; rc = r.replace(".", ",")
    sec = x['sec']; k = _h(x); c = COM.get(town, 'Penedès')
    what = {'comer': ('para comer o tomar algo', 'per menjar o fer un mos', 'to eat or have a drink'),
            'dormir': ('para alojarse', 'per allotjar-se', 'to stay'),
            'compras': ('para comprar', 'per comprar', 'for shopping'),
            'ocio': ('para el tiempo libre', 'per al temps lliure', 'for leisure'),
            'deportes': ('para hacer deporte', 'per fer esport', 'for sport'),
            'inmo': ('para comprar o alquilar vivienda', 'per comprar o llogar habitatge', 'to buy or rent a home'),
            'servicios': ('de servicios', 'de serveis', 'for services'), 'bodegas': ('de bodegas y cavas', 'de cellers i caves', 'for wineries')}[sec]
    A = [(f'{x["name"]} es un negocio de {town} ({es.lower()}) situado en {x["addr"]}. Es una de las direcciones mejor valoradas del municipio {what[0]}: tiene una nota media de {rc} sobre 5 en Google Maps, con {num(v,0)} opiniones.',
          f'{x["name"]} és un negoci de {town} ({ca.lower()}) situat a {x["addr"]}. És una de les adreces més ben valorades del municipi {what[1]}: té una nota mitjana de {rc} sobre 5 a Google Maps, amb {num(v,1)} opinions.',
          f'{x["name"]} ({en}) is at {x["addr"]}, {town}. It is one of the best-rated places in town {what[2]}, with an average score of {r} out of 5 on Google Maps from {num(v,2)} reviews.'),
         (f'En {x["addr"]}, en {town} ({c}), se encuentra {x["name"]}, {es.lower()} con {num(v,0)} opiniones en Google Maps y una nota media de {rc} sobre 5.',
          f'A {x["addr"]}, a {town} ({c}), hi ha {x["name"]}, {ca.lower()} amb {num(v,1)} opinions a Google Maps i una nota mitjana de {rc} sobre 5.',
          f'At {x["addr"]}, in {town} ({c}), you will find {x["name"]} ({en}), with {num(v,2)} Google Maps reviews and an average score of {r} out of 5.'),
         (f'{x["name"]} ({es.lower()}) está en {town}, en el {c}. Los visitantes le dan un {rc} sobre 5 en Google Maps a partir de {num(v,0)} opiniones, lo que la sitúa entre las opciones destacadas del municipio {what[0]}.',
          f'{x["name"]} ({ca.lower()}) és a {town}, {"a l’" if c.startswith("Alt") else "al "}{c}. Els visitants li donen un {rc} sobre 5 a Google Maps a partir de {num(v,1)} opinions, cosa que la situa entre les opcions destacades del municipi {what[1]}.',
          f'{x["name"]} ({en.lower()}) is in {town}, in the {c} area. Visitors rate it {r} out of 5 on Google Maps from {num(v,2)} reviews, making it one of the standout choices in town {what[2]}.')][k]
    w = WWPD['dir'].get(x['name']) if sec == 'bodegas' else None
    extra = ('', '', '')
    if w:
        _, a1, a2, a3 = WWPD['wineries'][w]
        extra = (' ' + a1 + ' Su historia, viñedos y vinos se explican en WorldWinePedia.', ' ' + a2 + ' La seva història, vinyes i vins s’expliquen a WorldWinePedia.', ' ' + a3 + ' Its history, vineyards and wines are covered on WorldWinePedia.')
    tail = ('Los horarios pueden cambiar en festivos y en verano, así que conviene confirmarlos antes de ir.', 'Els horaris poden canviar els festius i a l’estiu, així que convé confirmar-los abans d’anar-hi.', 'Opening hours may change on public holidays and in summer, so it is worth checking before you go.')
    if sec == 'bodegas': tail = ('Si quieres visitarla o hacer una cata, confirma antes horarios y reservas con la propia bodega.', 'Si la vols visitar o fer-hi un tast, confirma abans horaris i reserves amb el mateix celler.', 'If you want to visit or join a tasting, check opening times and bookings with the winery first.')
    return tuple(A[i] + extra[i] + ' ' + tail[i] for i in range(3))

WWP=WWPD
PROV={t['name']:('Barcelona' if t.get('alt') else 'Tarragona') for t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','towns.json')))}
def ficha(slug, town, x, items):
    q = f'https://www.google.com/maps?cid={x["cid"]}'
    d = 0.003
    osm = (f'https://www.openstreetmap.org/export/embed.html?bbox={x["lon"]-d:.6f}%2C{x["lat"]-d*.75:.6f}%2C{x["lon"]+d:.6f}%2C{x["lat"]+d*.75:.6f}'
           f'&amp;layer=mapnik&amp;marker={x["lat"]:.6f}%2C{x["lon"]:.6f}')
    rel = [y for y in items if y['sec'] == x['sec'] and y is not x][:6]
    acts = [f'<a class="pill" href="{q}" target="_blank" rel="noopener nofollow">Google Maps ↗</a>']
    if x['web']: acts.append(f'<a class="pill alt" href="{E(x["web"], quote=True)}" target="_blank" rel="noopener nofollow">Web ↗</a>')
    w=WWP['dir'].get(x['name']) if x['sec']=='bodegas' else None
    if w: acts.append(f'<a class="pill alt" href="https://worldwinepedia.com/es/bodegas/{w}/" data-u="https://worldwinepedia.com/es/bodegas/{w}/|https://worldwinepedia.com/es/bodegas/{w}/|https://worldwinepedia.com/en/wineries/{w}/" target="_blank" rel="noopener">WorldWinePedia ↗</a>')
    if x['tel']: acts.insert(0, f'<a class="pill" href="tel:{E(x["tel"])}"><span data-t="Llamar|Trucar|Call"></span> {phone(x["tel"])}</a>')
    facts = [f'<div><span class="tag" data-t="Dirección|Adreça|Address"></span><p>{E(x["addr"])}, {E(town)}</p></div>']
    if x['tel']: facts.append(f'<div><span class="tag" data-t="Teléfono|Telèfon|Phone"></span><p><a href="tel:{E(x["tel"])}">{phone(x["tel"])}</a></p></div>')
    if x['web']:
        host = urllib.parse.urlparse(x['web']).netloc.replace('www.', '')
        facts.append(f'<div><span class="tag">Web</span><p><a href="{E(x["web"], quote=True)}" target="_blank" rel="noopener nofollow">{E(host)}</a></p></div>')
    facts.append(f'<div><span class="tag" data-t="Valoración en Google|Valoració a Google|Google rating"></span><p>★ {x["rating"]:.1f} / 5 · {x["votes"]:,} <span data-t="opiniones|opinions|reviews"></span></p></div>')
    sec = SEC[x['sec']]
    baja = (f'<p class="baja" style="font-size:14px;margin:14px 0 0"><a href="/anade-tu-negocio/?baja=1&amp;m={slug}&amp;n={urllib.parse.quote(x["name"])}&amp;u={urllib.parse.quote("https://penedes.si/"+slug+"/directorio/"+x["slug"]+"/", safe="")}" rel="nofollow" style="color:#5b6b75" '
            f'data-t="{tr("¿Es tu negocio y prefieres no aparecer? Solicita la baja →","És el teu negoci i prefereixes no sortir-hi? Demana’n la baixa →","Is this your business and you’d rather not be listed? Ask for removal →")}"></a></p>')
    ld = {'@context': 'https://schema.org', '@type': 'LocalBusiness', 'name': x['name'], 'address': {'@type': 'PostalAddress', 'streetAddress': x['addr'], 'addressLocality': town, 'addressRegion': PROV.get(town, 'Barcelona'), 'addressCountry': 'ES'},
          'geo': {'@type': 'GeoCoordinates', 'latitude': x['lat'], 'longitude': x['lon']}, 'aggregateRating': {'@type': 'AggregateRating', 'ratingValue': x['rating'], 'reviewCount': x['votes']}}
    if x['tel']: ld['telephone'] = x['tel']
    if x['web']: ld['url'] = x['web']
    body = f'''<section class="wrap fic"><nav class="crumbs"><a href="/">Penedès</a> / <a href="/{slug}/">{E(town)}</a> / <a href="/{slug}/directorio/" data-t="Directorio|Directori|Directory"></a> / <a href="/{slug}/directorio/#{x["sec"]}" data-t="{T3(sec)}"></a></nav>
<div class="fgrid"><article><div class="tag" data-t="{T3(x["lab"])}"></div><h1 class="fh">{E(x["name"])}</h1>
<p class="stars">★ {x["rating"]:.1f} <small>· {x["votes"]:,} <span data-t="opiniones en Google|opinions a Google|Google reviews"></span></small></p>
<p class="lead" data-t="{E("|".join(desc(x, town)), quote=True)}"></p><div class="row acts">{"".join(acts)}</div>
<p class="muted" data-t="Actualizada: {stamp().split("|")[0]}|Actualitzada: {stamp().split("|")[1]}|Updated: {stamp().split("|")[2]}"></p></article>
<aside class="facts">{"".join(facts)}<iframe title="OpenStreetMap" loading="lazy" src="{osm}"></iframe>{baja}</aside></div></section>
<section class="band"><div class="wrap"><h2 data-t="{tr("Más en "+town+": "+sec[0].lower(),"Més a "+town+": "+sec[1].lower(),"More in "+town+": "+sec[2].lower())}"></h2><div class="dgrid">{"".join(card(slug,y) for y in rel)}</div>
<p><a class="pill alt" href="/{slug}/directorio/" data-t="← Todo el directorio|← Tot el directori|← Full directory"></a></p></div></section>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'''
    return shell(f'{x["name"]} · {town} · Penedès Sí', meta(x, town), slug, town, body, canon=f'/{slug}/directorio/{x["slug"]}/')

def listing(slug, town, items):
    counts = {k: sum(1 for x in items if x['sec'] == k) for k, *_ in SECTIONS}
    chips = [f'<button class="on" data-f="" data-t="Todo · {len(items)}|Tot · {len(items)}|All · {len(items)}"></button>']
    chips += [f'<button data-f="{k}" id="{k}" data-t="{es} · {counts[k]}|{ca} · {counts[k]}|{en} · {counts[k]}"></button>' for k, es, ca, en in SECTIONS if counts[k]]
    body = f'''<section class="wrap"><nav class="crumbs"><a href="/">Penedès</a> / <a href="/{slug}/">{E(town)}</a></nav>
<div class="tag" data-t="{tr(str(len(items))+" negocios","{} negocis".format(len(items)),str(len(items))+" places")}"></div><h1 class="fh" data-t="{tr("Directorio de "+town,"Directori de "+town,town+" directory")}"></h1>
<p class="lead" data-t="{tr("Restaurantes, alojamientos, tiendas, ocio y servicios de "+town+" con buena valoración en Google Maps. Cada ficha tiene dirección, teléfono, web y mapa.","Restaurants, allotjaments, botigues, lleure i serveis de "+town+" amb bona valoració a Google Maps. Cada fitxa té adreça, telèfon, web i mapa.","Restaurants, places to stay, shops, leisure and services in "+town+" with good Google Maps ratings. Each listing has address, phone, website and map.")}"></p>
<div class="filters">{"".join(chips)}<input id="q" type="search" data-p="Buscar…|Cerca…|Search…" aria-label="Buscar"></div>
<div class="dgrid" id="dl">{"".join(card(slug, x) for x in items)}</div><p class="muted" id="none" hidden data-t="Sin resultados.|Cap resultat.|No results."></p>
<div class="addbiz" style="margin:36px 0 8px;padding:22px 24px;border-radius:14px;background:#eaf3f1;display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between"><div><b data-t="¿Tu negocio no aparece?|El teu negoci no hi surt?|Is your business missing?"></b> <span data-t="Añádelo gratis en tres idiomas o pide que corrijamos tus datos.|Afegeix-lo gratis en tres idiomes o demana que corregim les teves dades.|Add it for free in three languages or ask us to correct your details."></span></div><a class="pill" href="/anade-tu-negocio/?m={slug}" data-t="Añade tu negocio →|Afegeix el teu negoci →|Add your business →"></a></div></section>'''
    js = '''<script>
const cs=[...document.querySelectorAll('#dl .dcard')],bs=[...document.querySelectorAll('.filters button')],q=document.getElementById('q');let f=(location.hash||'#').slice(1)
function run(){const w=q.value.toLowerCase().trim();let n=0;cs.forEach(c=>{const ok=(!f||c.dataset.s===f)&&(!w||c.dataset.n.includes(w));c.hidden=!ok;n+=ok});bs.forEach(b=>b.classList.toggle('on',b.dataset.f===f));document.getElementById('none').hidden=!!n}
bs.forEach(b=>b.onclick=()=>{f=b.dataset.f;history.replaceState(0,'',f?'#'+f:location.pathname+location.search);run()});q.oninput=run;run()
</script>'''
    return shell(f'Directorio de {town} · Penedès Sí', f'Restaurantes, hoteles, tiendas y servicios de {town} mejor valorados.', slug, town, body, js, canon=f'/{slug}/directorio/')

def build(slug, town, items):
    base = f'{ROOT}/{slug}/directorio'
    os.makedirs(base, exist_ok=True)
    open(f'{base}/index.html', 'w').write(listing(slug, town, items))
    for x in items:
        os.makedirs(f'{base}/{x["slug"]}', exist_ok=True)
        open(f'{base}/{x["slug"]}/index.html', 'w').write(ficha(slug, town, x, items))
    return len(items)
