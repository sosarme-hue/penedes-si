# Navegación transversal por categorías: genera /categorias/ y /categorias/<cat>/ cruzando los 41 municipios
# (negocios del directorio, lugares de las fichas, agenda y bodegas de WorldWinePedia).
# Uso: python3 _gen/categorias.py   (después de build.py; también actualiza el bloque de la portada)
import os, sys, json, glob, html, re, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dirpages import tr
import dirdata, blog
E = html.escape
GEN, ROOT = blog.GEN, blog.ROOT
T = blog.TOWNS
NAME = {s: T[s]['name'] for s in T}
def t3(d): return tr(d['es'], d['ca'], d['en'])
def n3(es, ca, en): return tr(es, ca, en)
DIR = {s: dirdata.load(s) for s in T}
AG = json.load(open(f'{GEN}/data/agenda.json')).get('events', {})
WWP = json.load(open(f'{GEN}/data/wwp.json'))

# Clasificación de los lugares de las fichas (por su nombre en castellano)
WINE = {'El pueblo entre viñas', 'Les Parellades', 'Viñedos', 'Finca del Gorner', 'Caves Codorníu', 'Finca de Can Codorníu', 'Caves Freixenet',
        'Edificio histórico de Freixenet', 'Galerías de cava', 'Viñas y campos', 'Mas Florit', 'Mas Guineu', 'Segura Viudas', 'Viñas del valle de Lavernó',
        'Antigua cooperativa vinícola', 'Paisaje de viñedos', 'Viñas de la Carrerada', 'Entre viñas', 'Elyssia by Freixenet', 'Cooperativa vinícola',
        'Viñedos de Els Pujols', 'Viñedos de Espitlles', 'Viñas y el Montagut', 'Sindicat Agrícola', 'Viñedos de Avinyonet', 'Masía Cal Vendrell'}
BEACH = {'Playa de Coma-ruga', 'Palmeras junto al mar', 'Playa de Calafell', 'Playas de Cunit'}
NATURE = {'Vistas a Montserrat', 'Pantano de Foix', 'Els Pèlags', 'Ruta de los Pèlags', 'Capçaleres del Foix', 'Puig Barbolí', 'La Mola',
          'Font de Santa Magdalena', 'Parc del Garraf', 'Sierras del Garraf', 'Mirador de la Creu de Font-rubí', 'Cruz del castillo y mirador',
          'Vistas desde el castillo', 'Turons de Sant Pau i Sant Jaume', 'Puig Francàs', 'Rebaños en Les Solanes', 'La Talaia', 'Marmellar',
          'Santa Magdalena al atardecer', 'El Pla de Cavalls', 'Bellavista', 'Horno de cal d’en Ràfols', 'El conjunto al atardecer'}
NOT_HERIT = WINE | BEACH | NATURE | {'Vista del pueblo', 'El pueblo', 'Font-rubí', 'Sant Sadurní', 'Lavern', "Sant Pau d'Ordal", 'L’ou com balla'}

def sights(pred):
    out = []
    for s in sorted(T, key=lambda k: NAME[k]):
        if T[s].get('ext'): continue
        for x in T[s]['sights']:
            if pred(x['name']['es']): out.append((s, x))
    return out

def biz(pred):
    out = [(s, x) for s in T for x in DIR[s] if pred(x)]
    out.sort(key=lambda p: (-(p[1]['rating'] * min(p[1]['votes'], 400)), p[1]['name']))
    return out

REST_EXTRA = {'Bar & grill', 'Grill', 'Tapas bar', 'Wine bar'}
RURAL = {'Country house', 'Cottage', 'Bed & breakfast', 'Guest house', 'Inn', 'Farmstay'}
CATS = [
 dict(slug='enoturismo', href='/enoturismo/', es='Enoturismo', ca='Enoturisme', en='Wine tourism', ico='🍇',
      d=('Bodegas que abren sus puertas, viñedos, caves modernistas y paisajes del vino en todo el Penedès.', 'Cellers que obren les portes, vinyes, caves modernistes i paisatges del vi a tot el Penedès.', 'Wineries open to visitors, vineyards, modernist cava cellars and wine landscapes across the Penedès.'),
      sights=lambda n: n in WINE, biz=lambda x: x['type'] == 'Winery', wwp=True),
 dict(slug='bodegas-y-cavas', es='Bodegas y cavas', ca='Cellers i caves', en='Wineries & cava', ico='🍾',
      d=('Todas las bodegas, cavas, viñedos y tiendas de vino del directorio, ordenadas por valoración.', 'Tots els cellers, caves, vinyes i botigues de vi del directori, ordenats per valoració.', 'Every winery, cava house, vineyard and wine shop in the directory, sorted by rating.'),
      biz=lambda x: x['sec'] == 'bodegas' or x['type'] == 'Wine store'),
 dict(slug='restaurantes', es='Restaurantes', ca='Restaurants', en='Restaurants', ico='🍽️',
      d=('Los restaurantes mejor valorados de los 41 municipios: cocina catalana, brasa, arroces, tapas y cocina de mercado.', 'Els restaurants més ben valorats dels 41 municipis: cuina catalana, brasa, arrossos, tapes i cuina de mercat.', 'The best-rated restaurants in the 41 towns: Catalan cooking, grills, rice dishes, tapas and market cuisine.'),
      biz=lambda x: x['sec'] == 'comer' and ('restaurant' in x['type'].lower() or x['type'] in REST_EXTRA)),
 dict(slug='alojamientos-rurales', es='Alojamientos rurales', ca='Allotjaments rurals', en='Rural stays', ico='🏡',
      d=('Casas rurales, masías y casas de huéspedes entre viñas, y también hoteles y campings del Penedès.', 'Cases rurals, masies i cases d’hostes entre vinyes, i també hotels i càmpings del Penedès.', 'Country houses, farmhouses and guesthouses among the vines, plus hotels and campsites in the Penedès.'),
      biz=lambda x: x['type'] in RURAL, biz2=lambda x: x['sec'] == 'dormir' and x['type'] not in RURAL,
      h2=('Hoteles, campings y otros alojamientos', 'Hotels, càmpings i altres allotjaments', 'Hotels, campsites and other places to stay')),
 dict(slug='playas', es='Playas', ca='Platges', en='Beaches', ico='🏖️',
      d=('Las playas del Baix Penedès, de Cunit a Coma-ruga, con sus chiringuitos y paseos marítimos.', 'Les platges del Baix Penedès, de Cunit a Coma-ruga, amb els xiringuitos i passejos marítims.', 'The Baix Penedès beaches, from Cunit to Coma-ruga, with their beach bars and promenades.'),
      sights=lambda n: n in BEACH, biz=lambda x: x['type'] == 'Beach bar', towns=['cunit', 'calafell', 'el-vendrell']),
 dict(slug='castillos-y-patrimonio', es='Castillos y patrimonio', ca='Castells i patrimoni', en='Castles & heritage', ico='🏰',
      d=('Castillos de la antigua frontera, iglesias románicas, restos romanos, modernismo y museos de todo el Penedès.', 'Castells de l’antiga frontera, esglésies romàniques, restes romanes, modernisme i museus de tot el Penedès.', 'Castles of the old frontier, Romanesque churches, Roman remains, modernisme and museums across the Penedès.'),
      sights=lambda n: n not in NOT_HERIT, biz=lambda x: x['type'] in ('Museum', 'Historical landmark', 'Tourist attraction', 'Castle')),
 dict(slug='senderismo', es='Senderismo y naturaleza', ca='Senderisme i natura', en='Hiking & nature', ico='🥾',
      d=('Miradores, sierras, el pantano de Foix, el Garraf y rutas a pie entre viñas y bosques.', 'Miradors, serres, el pantà de Foix, el Garraf i rutes a peu entre vinyes i boscos.', 'Viewpoints, hills, the Foix reservoir, the Garraf and walks among vineyards and woods.'),
      sights=lambda n: n in NATURE, biz=lambda x: x['type'] in ('Hiking area', 'Park', 'Nature preserve', 'Adventure sports center')),
 dict(slug='agenda', es='Agenda cultural', ca='Agenda cultural', en='What’s on', ico='🎭',
      d=('Conciertos, exposiciones, fiestas y actividades de todos los municipios, ordenados por fecha. Se actualiza cada semana.', 'Concerts, exposicions, festes i activitats de tots els municipis, ordenats per data. S’actualitza cada setmana.', 'Concerts, exhibitions, festivals and activities in every town, by date. Updated weekly.'), agenda=True),
 dict(slug='comercios-y-servicios', es='Comercios y servicios', ca='Comerços i serveis', en='Shops & services', ico='🛍️',
      d=('Tiendas de producto local, panaderías, moda, talleres, farmacias y servicios de cada municipio.', 'Botigues de producte local, fleques, moda, tallers, farmàcies i serveis de cada municipi.', 'Local produce shops, bakeries, fashion, garages, pharmacies and services in every town.'),
      biz=lambda x: x['sec'] in ('compras', 'servicios', 'ocio', 'deportes') and x['type'] != 'Wine store'),
 dict(slug='inmobiliarias', es='Inmobiliarias', ca='Immobiliàries', en='Estate agents', ico='🏠',
      d=('Agencias inmobiliarias para comprar o alquilar vivienda en el Penedès.', 'Agències immobiliàries per comprar o llogar habitatge al Penedès.', 'Estate agents to buy or rent a home in the Penedès.'),
      biz=lambda x: x['sec'] == 'inmo'),
]

CCSS = ('.hsearch{display:flex;gap:8px;margin:14px 0 4px;max-width:720px}.hsearch input{flex:1;min-width:0;font:inherit;font-size:17px;padding:13px 18px;border:2px solid #d9c9b8;border-radius:999px}.hsearch button{flex:none;font:700 15px system-ui;padding:0 22px;border:0;border-radius:999px;background:#5a1530;color:#fff;cursor:pointer}'
        '.cgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px;margin:18px 0}'
        '.ccat{display:flex;flex-direction:column;justify-content:flex-end;min-height:150px;padding:16px;border-radius:16px;color:#fff;text-decoration:none;background-size:cover;background-position:center;box-shadow:0 2px 10px #0002}'
        '.ccat b{font-size:20px;line-height:1.15}.ccat small{opacity:.9;margin-top:4px}.ccat i{font-style:normal;font-size:26px}'
        '.chips{display:flex;flex-wrap:wrap;gap:6px;margin:14px 0 18px}.chips button{border:1px solid #d9c9b8;background:#fff;border-radius:20px;padding:6px 12px;font:600 13px system-ui;cursor:pointer}.chips button.on{background:#5a1530;color:#fff;border-color:#5a1530}'
        '.ilist{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}.it{display:flex;gap:12px;align-items:flex-start;background:#fff;border:1px solid #eadfcd;border-radius:14px;padding:12px 14px;text-decoration:none;color:inherit}'
        '.it .r{min-width:52px;text-align:center;background:#5a1530;color:#fff;border-radius:10px;padding:6px 4px;font-weight:700}.it .r small{display:block;font-weight:400;font-size:11px;opacity:.85}.it b{display:block}.it small{color:#666}.it .tw{display:inline-block;margin-top:4px;font-size:12px;color:#136563;font-weight:600}'
        '.sgrid2{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}.sc{background:#fff;border:1px solid #eadfcd;border-radius:14px;overflow:hidden;text-decoration:none;color:inherit}.sc img{width:100%;aspect-ratio:3/2;object-fit:cover;display:block}.sc div{padding:10px 14px}.sc h3{margin:0 0 4px;font-size:18px}.sc p{margin:0;font-size:14px;color:#3d4d56;line-height:1.45}.sc .tw{display:block;margin-top:6px;font-size:12px;color:#136563;font-weight:600}'
        '.evl{list-style:none;padding:0}.evl li{display:flex;gap:14px;background:#fff;border:1px solid #eadfcd;border-radius:12px;padding:10px 14px;margin:8px 0}.evl .dt{min-width:92px;font-weight:700;color:#5a1530}.evl a{color:inherit}.evl small{color:#666}'
        '.cnav{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0}.cnav a{font-size:13px}.hide{display:none!important}')

def cover(c):
    for s, x in sights(c['sights']) if c.get('sights') else []:
        return f'/img/{s}/{x["key"]}.jpg'
    return {'bodegas-y-cavas': '/img/sant-sadurni-d-anoia/codorniu.jpg', 'restaurantes': '/img/vilafranca-del-penedes/hero.jpg',
            'alojamientos-rurales': '/img/subirats/hero.jpg', 'agenda': '/img/el-vendrell/hero.jpg',
            'comercios-y-servicios': '/img/l-arboc/hero.jpg', 'inmobiliarias': '/img/cunit/hero.jpg'}.get(c['slug'], '/img/subirats/hero.jpg')

def tile(c):
    return (f'<a class="ccat" href="{c.get("href") or "/categorias/"+c["slug"]+"/"}" style="background-image:linear-gradient(180deg,#0000 20%,#2a1424e6),url({cover(c)})">'
            f'<i>{c["ico"]}</i><b data-t="{n3(c["es"], c["ca"], c["en"])}"></b></a>')

def item(s, x):
    return (f'<a class="it" data-tw="{s}" href="/{s}/directorio/{x["slug"]}/"><span class="r">★ {x["rating"]:.1f}<small>{x["votes"]:,}</small></span>'
            f'<span><b>{E(x["name"])}</b><small data-t="{tr(*x["lab"])}"></small><br><span class="tw">{E(NAME[s])}</span></span></a>')

def scard(s, x):
    return (f'<a class="sc" data-tw="{s}" href="/{s}/#ver"><img src="/img/{s}/{x["key"]}.jpg" alt="{E(x["name"]["es"], quote=True)}" loading="lazy">'
            f'<div><h3 data-t="{t3(x["name"])}"></h3><p data-t="{t3(x["d"])}"></p><span class="tw">{E(NAME[s])} →</span></div></a>')

MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
def fdate(a, b):
    def f(d): y, m, dd = d.split('-'); return f'{int(dd)} {MES[int(m) - 1]}'
    return f(a) if not b or b == a else f'{f(a)} – {f(b)}'

def chips(towns):
    return ('<div class="chips" id="chips"><button class="on" data-f="" data-t="Todos|Tots|All"></button>' +
            ''.join(f'<button data-f="{s}">{E(NAME[s])}</button>' for s in sorted(towns, key=lambda k: NAME[k])) + '</div>')

FJS = ('<script>document.querySelectorAll("#chips button").forEach(b=>b.onclick=()=>{document.querySelectorAll("#chips button").forEach(x=>x.classList.toggle("on",x===b));'
       'const f=b.dataset.f;document.querySelectorAll("[data-tw]").forEach(e=>e.classList.toggle("hide",!!f&&e.dataset.tw!==f))})</script>')

def catnav(cur):
    return '<div class="cnav">' + ''.join(f'<a class="pill{" alt" if c["slug"] != cur else ""}" href="{c.get("href") or "/categorias/"+c["slug"]+"/"}" data-t="{c["ico"]} {n3(c["es"], c["ca"], c["en"])}"></a>' for c in CATS) + '</div>'

def page(c):
    parts, towns, count = [], set(), 0
    today = datetime.date.today().isoformat()
    if c.get('towns'):
        parts.append('<p class="row">' + ''.join(f'<a class="pill" href="/{s}/">{E(NAME[s])} →</a>' for s in c['towns']) + '</p>')
    if c.get('sights'):
        ss = sights(c['sights']); towns |= {s for s, _ in ss}; count += len(ss)
        if ss: parts.append(f'<h2 data-t="{n3("Lugares para visitar", "Llocs per visitar", "Places to visit")}"></h2><div class="sgrid2">{"".join(scard(s, x) for s, x in ss)}</div>')
    if c.get('wwp'):
        cards = ''
        for town, cfg in WWP['towns'].items():
            for w in cfg['w']:
                nm, a, b, d = WWP['wineries'][w]; u = f'https://worldwinepedia.com/es/bodegas/{w}/'
                cards += (f'<a class="it" data-tw="{town}" href="{u}" data-u="{u}|{u}|https://worldwinepedia.com/en/wineries/{w}/" target="_blank" rel="noopener"><span class="r">🍷</span>'
                          f'<span><b>{E(nm)}</b><small data-t="{E(a + "|" + b + "|" + d, quote=True)}"></small><br><span class="tw">{E(NAME[town])} · WorldWinePedia ↗</span></span></a>')
                towns.add(town)
        parts.append(f'<h2 data-t="{n3("Grandes bodegas en la enciclopedia del vino", "Grans cellers a l’enciclopèdia del vi", "Leading wineries in the wine encyclopedia")}"></h2><div class="ilist">{cards}</div>')
    if c.get('biz'):
        bs = biz(c['biz']); towns |= {s for s, _ in bs}; count += len(bs)
        h = n3('Bodegas con visitas', 'Cellers amb visites', 'Wineries with visits') if c['slug'] == 'enoturismo' else n3('Los mejor valorados', 'Els més ben valorats', 'Top rated')
        if bs: parts.append(f'<h2 data-t="{h}"></h2><div class="ilist">{"".join(item(s, x) for s, x in bs)}</div>')
    if c.get('biz2'):
        bs = biz(c['biz2']); towns |= {s for s, _ in bs}; count += len(bs)
        if bs: parts.append(f'<h2 data-t="{n3(*c["h2"])}"></h2><div class="ilist">{"".join(item(s, x) for s, x in bs)}</div>')
    if c.get('agenda'):
        evs = sorted(((e, s) for s, l in AG.items() if s in T for e in l if (e.get('end') or e['start']) >= today), key=lambda p: (p[0]['start'], p[0]['title']))
        towns |= {s for _, s in evs}; count += len(evs)
        lis = ''.join(f'<li data-tw="{s}"><span class="dt">{fdate(e["start"], e.get("end"))}</span><span><a href="{E(e.get("url") or "/" + s + "/#agenda", quote=True)}" target="_blank" rel="noopener"><b>{E(e["title"])}</b></a><br><small>{E(e.get("place") or "")} · {E(NAME[s])}</small></span></li>' for e, s in evs)
        parts.append(f'<ul class="evl">{lis}</ul><p class="muted" data-t="{n3("Fuentes: agendas de los ayuntamientos, Diputació de Barcelona y Agenda Cultural de Catalunya.", "Fonts: agendes dels ajuntaments, Diputació de Barcelona i Agenda Cultural de Catalunya.", "Sources: town council agendas, Diputació de Barcelona and the Catalan cultural agenda.")}"></p>')
    if c['slug'] in ('inmobiliarias', 'comercios-y-servicios'):
        parts.append(f'<p><a class="pill" href="/anade-tu-negocio/" data-t="{n3("¿Tienes un negocio en el Penedès? Añádelo gratis →", "Tens un negoci al Penedès? Afegeix-lo gratis →", "Own a business in the Penedès? Add it for free →")}"></a></p>')
    body = (f'<section class="wrap"><nav class="crumbs"><a href="/">Penedès</a> / <a href="/categorias/" data-t="Categorías|Categories|Categories"></a> / <span data-t="{n3(c["es"], c["ca"], c["en"])}"></span></nav>'
            f'<div class="tag" data-t="{n3("Todo el Penedès", "Tot el Penedès", "The whole Penedès")}"></div><h1 data-t="{c["ico"]} {n3(c["es"], c["ca"], c["en"])}"></h1>'
            f'<p class="lead" data-t="{n3(*c["d"])}"></p>{catnav(c["slug"])}{chips(towns) if len(towns) > 1 else ""}{"".join(parts)}</section>{FJS}'
            '<script>self.onlang=()=>document.querySelectorAll("[data-u]").forEach(x=>x.href=x.dataset.u.split("|")[l])</script>')
    title = f'{c["es"]} en el Penedès · Penedès Sí'
    return blog.shell(title, c['d'][0], f'/categorias/{c["slug"]}/', body, cover(c).lstrip('/')).replace('</style>', CCSS + '</style>', 1), count


WINE_REST = {'La Torre de Codorníu', 'Familia Torres - Masía Mas Rabell', 'Restaurant Masia Canals & Munné'}
WINE_EV = re.compile(r'\b(vi|vins|vino|vinos|wine|cava|caves|verema|vendimia|tast|cata|celler|bodega|most)\b', re.I)
def enoturismo():
    import escapadas
    c = CATS[0]; today = datetime.date.today().isoformat()
    sec = [('lugares', ('Paisajes y caves', 'Paisatges i caves', 'Landscapes and cellars')), ('bodegas', ('Todas las bodegas', 'Tots els cellers', 'All wineries')),
           ('grandes', ('Grandes bodegas', 'Grans cellers', 'Leading wineries')), ('restaurante', ('Bodegas con restaurante', 'Cellers amb restaurant', 'Wineries with a restaurant')),
           ('dormir', ('Dormir entre viñedos', 'Dormir entre vinyes', 'Stay among the vines')), ('rutas', ('Rutas del cava y del vino', 'Rutes del cava i del vi', 'Cava and wine routes')),
           ('vendimia', ('Vendimia y fiestas del vino', 'Verema i festes del vi', 'Harvest and wine festivals')), ('pronto', ('Experiencias', 'Experiències', 'Experiences'))]
    nav = '<div class="cnav">' + ''.join(f'<a class="pill alt" href="#{a}" data-t="{n3(*t)}"></a>' for a, t in sec) + '</div>'
    H = lambda a, t, sub='': f'<section class="wrap" id="{a}"><div class="tag" data-t="Enoturismo|Enoturisme|Wine tourism"></div><h2 data-t="{n3(*t)}"></h2>' + (f'<p class="lead" data-t="{n3(*sub)}"></p>' if sub else '')
    ss = sights(lambda n: n in WINE)
    bods = biz(lambda x: x['sec'] == 'bodegas'); btowns = {s for s, _ in bods}
    wcards = ''
    for town, cfg in WWP['towns'].items():
        for w in cfg['w']:
            nm, a, b, d = WWP['wineries'][w]; u = f'https://worldwinepedia.com/es/bodegas/{w}/'
            wcards += (f'<a class="it" href="{u}" data-u="{u}|{u}|https://worldwinepedia.com/en/wineries/{w}/" target="_blank" rel="noopener"><span class="r">🍷</span>'
                       f'<span><b>{E(nm)}</b><small data-t="{E(a + "|" + b + "|" + d, quote=True)}"></small><br><span class="tw">{E(NAME[town])} · WorldWinePedia ↗</span></span></a>')
    rest = [(s, x) for s in T for x in DIR[s] if x['name'] in WINE_REST or x['name'] == 'Elyssia by Freixenet']
    rural = biz(lambda x: x['type'] in RURAL)
    rutas = [r for r in escapadas.R if r['slug'] in ('vinas-y-cava', 'montserrat-entre-vinas')]
    evs = sorted(((e, s) for s, l in AG.items() if s in T for e in l if (e.get('end') or e['start']) >= today and WINE_EV.search(e['title'])), key=lambda p: p[0]['start'])
    lis = ''.join(f'<li><span class="dt">{fdate(e["start"], e.get("end"))}</span><span><a href="{E(e.get("url") or "/" + s + "/#agenda", quote=True)}" target="_blank" rel="noopener"><b>{E(e["title"])}</b></a><br><small>{E(e.get("place") or "")} · {E(NAME[s])}</small></span></li>' for e, s in evs)
    dop = ''.join(f'<a class="pill alt" href="https://worldwinepedia.com/es/{es}/" data-u="https://worldwinepedia.com/es/{es}/|https://worldwinepedia.com/es/{es}/|https://worldwinepedia.com/en/{en}/" target="_blank" rel="noopener" data-t="{n3(a, b, d)} ↗"></a>' for es, en, a, b, d in (WWP['topics'][k] for k in ('penedes', 'cava', 'xarel-lo', 'historia-del-cava')))
    body = (f'<section class="wrap"><nav class="crumbs"><a href="/">Penedès</a> / <span data-t="Enoturismo|Enoturisme|Wine tourism"></span></nav><div class="tag" data-t="{n3("Todo el Penedès", "Tot el Penedès", "The whole Penedès")}"></div>'
            f'<h1 data-t="{n3("Enoturismo en el Penedès", "Enoturisme al Penedès", "Wine tourism in the Penedès")}"></h1>'
            f'<p class="lead" data-t="{n3("Bodegas, caves, viñedos, restaurantes y alojamientos entre viñas en la tierra del cava y de la D.O. Penedès. Aquí encontrarás dónde ir; la historia de cada bodega, las variedades y las denominaciones están en WorldWinePedia.", "Cellers, caves, vinyes, restaurants i allotjaments entre vinyes a la terra del cava i de la D.O. Penedès. Aquí trobaràs on anar; la història de cada celler, les varietats i les denominacions són a WorldWinePedia.", "Wineries, cava cellars, vineyards, restaurants and places to stay among the vines in the land of cava and the Penedès D.O. Here you will find where to go; each winery’s history, the grape varieties and the appellations are on WorldWinePedia.")}"></p>{nav}</section>'
            + H(*sec[0]) + f'<div class="sgrid2">{"".join(scard(s, x) for s, x in ss)}</div></section>'
            + H(*sec[1], ('Las ' + str(len(bods)) + ' bodegas, cavas, viñedos y tiendas de vino del directorio, ordenadas por valoración. Filtra por municipio.', 'Els ' + str(len(bods)) + ' cellers, caves, vinyes i botigues de vi del directori, ordenats per valoració. Filtra per municipi.', 'The ' + str(len(bods)) + ' wineries, cava houses, vineyards and wine shops in the directory, sorted by rating. Filter by town.'))
            + chips(btowns) + f'<div class="ilist">{"".join(item(s, x) for s, x in bods)}</div></section>'
            + H(*sec[2], ('Historia, viñedos y vinos de las bodegas del Penedès con ficha en WorldWinePedia.', 'Història, vinyes i vins dels cellers del Penedès amb fitxa a WorldWinePedia.', 'History, vineyards and wines of the Penedès wineries profiled on WorldWinePedia.')) + f'<div class="ilist">{wcards}</div></section>'
            + H(*sec[3]) + f'<div class="ilist">{"".join(item(s, x) for s, x in rest)}</div></section>'
            + H(*sec[4], ('Casas rurales y masías de los municipios del Penedès, muchas rodeadas de viñedos.', 'Cases rurals i masies dels municipis del Penedès, moltes envoltades de vinyes.', 'Country houses and farmhouses in the Penedès towns, many surrounded by vineyards.')) + f'<div class="ilist">{"".join(item(s, x) for s, x in rural)}</div></section>'
            + H(*sec[5]) + f'<div class="ecards">{"".join(escapadas.card(r) for r in rutas)}</div><p class="row">{dop}</p></section>'
            + H(*sec[6], ('La vendimia en el Penedès suele empezar a finales de agosto con las variedades más tempranas y se alarga hasta octubre. Estos son los próximos actos relacionados con el vino y el cava en la agenda de los municipios.', 'La verema al Penedès sol començar a finals d’agost amb les varietats més primerenques i s’allarga fins a l’octubre. Aquests són els propers actes relacionats amb el vi i el cava a l’agenda dels municipis.', 'The Penedès harvest usually starts in late August with the earliest varieties and runs into October. These are the upcoming wine and cava events in the town agendas.'))
            + (f'<ul class="evl">{lis}</ul>' if lis else f'<p class="muted" data-t="{n3("Ahora mismo no hay actos del vino en la agenda. Se actualiza cada semana.", "Ara mateix no hi ha actes del vi a l’agenda. S’actualitza cada setmana.", "No wine events on the agenda right now. Updated weekly.")}"></p>') + '</section>'
            + H(*sec[7], ('Estamos preparando las secciones de cavas visitables, catas y degustaciones, visitas guiadas, enoturismo familiar, gastronomía y maridajes, experiencias privadas y eventos y bodas en bodegas. Antes de publicarlas verificamos con cada bodega qué ofrece, precios, horarios e idiomas.', 'Estem preparant les seccions de caves visitables, tasts i degustacions, visites guiades, enoturisme familiar, gastronomia i maridatges, experiències privades i esdeveniments i casaments en cellers. Abans de publicar-les verifiquem amb cada celler què ofereix, preus, horaris i idiomes.', 'We are preparing sections on cava cellars to visit, tastings, guided tours, family wine tourism, food and wine pairing, private experiences, and events and weddings at wineries. Before publishing we check with each winery what it offers, prices, opening times and languages.'))
            + f'<p><a class="pill" href="/anade-tu-negocio/" data-t="{n3("¿Tienes una bodega? Envíanos tus visitas y experiencias →", "Tens un celler? Envia’ns les teves visites i experiències →", "Own a winery? Send us your tours and experiences →")}"></a></p></section>'
            + FJS + '<script>self.onlang=()=>document.querySelectorAll("[data-u]").forEach(x=>x.href=x.dataset.u.split("|")[l])</script>')
    os.makedirs(f'{ROOT}/enoturismo', exist_ok=True)
    html_ = blog.shell('Enoturismo en el Penedès: bodegas, caves, rutas y dónde dormir · Penedès Sí', 'Bodegas, caves, viñedos, restaurantes y alojamientos entre viñas del Penedès.', '/enoturismo/', body, 'img/sant-sadurni-d-anoia/codorniu.jpg')
    open(f'{ROOT}/enoturismo/index.html', 'w').write(html_.replace('</style>', CCSS + escapadas.ECSS + '</style>', 1))
    return len(bods)

def build():
    counts = {}
    counts['enoturismo-hub'] = enoturismo()
    for c in CATS:
        if c.get('href'): continue
        os.makedirs(f'{ROOT}/categorias/{c["slug"]}', exist_ok=True)
        h, counts[c['slug']] = page(c)
        open(f'{ROOT}/categorias/{c["slug"]}/index.html', 'w').write(h)
    body = (f'<section class="wrap"><nav class="crumbs"><a href="/">Penedès</a> / <span data-t="Categorías|Categories|Categories"></span></nav>'
            f'<h1 data-t="{n3("Explora el Penedès por temas", "Explora el Penedès per temes", "Explore the Penedès by theme")}"></h1>'
            f'<p class="lead" data-t="{n3("Encuentra bodegas, restaurantes, alojamientos, playas, castillos, rutas y actos de los 41 municipios sin tener que saber antes a qué pueblo ir.", "Troba cellers, restaurants, allotjaments, platges, castells, rutes i actes dels 41 municipis sense haver de saber abans a quin poble anar.", "Find wineries, restaurants, places to stay, beaches, castles, walks and events in all 41 towns without knowing in advance which one to visit.")}"></p>'
            f'<div class="cgrid">{"".join(tile(c) for c in CATS)}</div></section>')
    open(f'{ROOT}/categorias/index.html', 'w').write(blog.shell('Explora el Penedès por categorías · Penedès Sí', 'Bodegas, restaurantes, alojamientos, playas, castillos, senderismo y agenda de los 41 municipios del Penedès.', '/categorias/', body).replace('</style>', CCSS + '</style>', 1))
    # portada: bloque de categorías y enlace en el menú
    idx = f'{ROOT}/index.html'; s = open(idx).read()
    blk = (f'<!--CAT--><section class="wrap" id="categorias"><div class="tag" data-t="{n3("Explora por temas", "Explora per temes", "Explore by theme")}"></div>'
           f'<h2 data-t="{n3("¿Qué te apetece hacer en el Penedès?", "Què et ve de gust fer al Penedès?", "What would you like to do in the Penedès?")}"></h2>'
           f'<form class="hsearch" action="/buscar/" method="get"><input name="q" type="search" aria-label="Buscar" placeholder="Busca bodegas, playas, castillos, restaurantes…"><button data-t="{n3("Buscar", "Cercar", "Search")}"></button></form><div class="cgrid">{"".join(tile(c) for c in CATS)}</div></section><!--/CAT-->')
    if '<!--CAT-->' in s: s = re.sub(r'<!--CAT-->.*?<!--/CAT-->', lambda m: blk, s, count=1, flags=re.S)
    else: s = s.replace('<section class="wrap" id="towns">', blk + '<section class="wrap" id="towns">', 1)
    if '.ccat{' not in s: s = s.replace('</style>', CCSS + '</style>', 1)
    elif '.hsearch{' not in s: s = s.replace('</style>', CCSS.split('}.cgrid')[0].rsplit('.hsearch button',1)[0] + CCSS[CCSS.index('.hsearch button'):CCSS.index('}', CCSS.index('.hsearch button'))+1] + '</style>', 1)
    if 'href="/categorias/"' not in s.split('</header>')[0]:
        s = s.replace('<a href="/escapadas/" data-t="Escapadas|Escapades|Day trips"></a>', '<a href="/categorias/" data-t="Categorías|Categories|Categories"></a><a href="/escapadas/" data-t="Escapadas|Escapades|Day trips"></a>', 1)
    open(idx, 'w').write(s)
    print('categorias', counts)
    import postfix; postfix.run()

if __name__ == '__main__': build()
