# Genera /<municipio>/index.html y /<municipio>/logo.svg a partir de _gen/towns/<slug>.json
# Uso: python3 _gen/build.py [slug ...]   (sin argumentos: todos los que tengan ficha)
import os,sys,json,html,glob,datetime,urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from footer import FO, FC
GEN=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(GEN)
_TD={t['name']:t for t in json.load(open(os.path.join(GEN,'data','towns.json')))}
def LD(s,T_):
    d=_TD.get(T_['name'],{})
    o={'@context':'https://schema.org','@type':'TouristDestination','name':T_['name'],'url':f'https://penedes.si/{s}/','description':T_['intro']['es'],
       'image':f'https://penedes.si/img/{s}/hero.jpg','containedInPlace':{'@type':'AdministrativeArea','name':('Alt Penedès, Barcelona' if d.get('alt',True) else 'Baix Penedès, Tarragona')+', Cataluña, España'}}
    if d.get('lat'): o['geo']={'@type':'GeoCoordinates','latitude':round(d['lat'],5),'longitude':round(d['lon'],5)}
    same=[d[k] for k in ('item','es','ca','en') if d.get(k)]
    if same: o['sameAs']=same
    return json.dumps(o,ensure_ascii=False).replace('</','<\\/')
E=html.escape
TOWNS={t['name']:t for t in json.load(open(f'{GEN}/data/towns.json'))}
AG=json.load(open(f'{GEN}/data/agenda.json')) if os.path.exists(f'{GEN}/data/agenda.json') else {}
CAT={'Mexican restaurant':('Mexicano','Mexicà','Mexican'),'Barbecue restaurant':('Brasa','Brasa','Grill'),'Spanish restaurant':('Cocina española','Cuina espanyola','Spanish'),'Resort hotel':('Hotel resort','Hotel resort','Resort hotel'),'Espresso bar':('Cafetería','Cafeteria','Café'),'Historical landmark':('Monumento','Monument','Landmark'),'Restaurant':('Restaurante','Restaurant','Restaurant'),'Mediterranean restaurant':('Cocina mediterránea','Cuina mediterrània','Mediterranean'),
'Catalonian restaurant':('Cocina catalana','Cuina catalana','Catalan cuisine'),'Seafood restaurant':('Marisquería','Marisqueria','Seafood'),
'Tapas bar':('Tapas','Tapes','Tapas'),'Wine bar':('Vinoteca','Vinoteca','Wine bar'),'Bar & grill':('Brasa','Brasa','Grill'),
'Pizza restaurant':('Pizzería','Pizzeria','Pizza'),'Italian restaurant':('Italiano','Italià','Italian'),'Japanese restaurant':('Japonés','Japonès','Japanese'),
'Café':('Cafetería','Cafeteria','Café'),'Bakery':('Panadería','Fleca','Bakery'),'Pastry shop':('Pastelería','Pastisseria','Pastry shop'),
'Ice cream shop':('Heladería','Gelateria','Ice cream'),'Beach bar':('Chiringuito','Xiringuito','Beach bar'),'Bar':('Bar','Bar','Bar'),
'Hotel':('Hotel','Hotel','Hotel'),'Holiday apartment rental':('Apartamento turístico','Apartament turístic','Holiday rental'),
'Campground':('Camping','Càmping','Campsite'),'Guest house':('Pensión','Pensió','Guest house'),'Bed & breakfast':('Casa de huéspedes','Casa d\'hostes','B&B'),
'Country house':('Casa rural','Casa rural','Country house'),'Hostel':('Albergue','Alberg','Hostel'),
'Winery':('Bodega','Celler','Winery'),'Garden center':('Centro de jardinería','Centre de jardineria','Garden centre'),'Spa':('Spa','Spa','Spa'),
'Wedding venue':('Masía para eventos','Masia per a esdeveniments','Event venue'),'Museum':('Museo','Museu','Museum'),'Marina':('Puerto deportivo','Port esportiu','Marina'),
'Shop':('Tienda','Botiga','Shop'),'Gourmet grocery store':('Tienda gourmet','Botiga gourmet','Gourmet shop'),'Butcher shop':('Carnicería','Carnisseria','Butcher'),
'Market':('Mercado','Mercat','Market'),'Bookstore':('Librería','Llibreria','Bookshop'),'Boat tour agency':('Excursiones en barco','Excursions en vaixell','Boat trips'),
'Water sports':('Deportes náuticos','Esports nàutics','Water sports'),'Golf course':('Golf','Golf','Golf course'),'Amusement park':('Parque de ocio','Parc de lleure','Leisure park'),
'Chocolate shop':('Chocolatería','Xocolateria','Chocolate shop'),'Wine store':('Tienda de vinos','Botiga de vins','Wine shop'),'Florist':('Floristería','Floristeria','Florist'),
'Brewery':('Cervecería artesana','Cerveseria artesana','Brewery'),'Diving center':('Centro de buceo','Centre de busseig','Diving centre'),'Riding school':('Hípica','Hípica','Riding school'),
'Escape room center':('Escape room','Escape room','Escape room'),'Farm shop':('Tienda de payés','Botiga de pagès','Farm shop'),'Bicycle rental':('Alquiler de bicis','Lloguer de bicis','Bike hire'),'Bicycle store':('Tienda de bicis','Botiga de bicis','Bike shop'),'Climbing gym':('Rocódromo','Rocòdrom','Climbing gym'),'Takeaway':('Comida para llevar','Menjar per emportar','Takeaway'),'Sushi restaurant':('Sushi','Sushi','Sushi'),'Hamburger restaurant':('Hamburguesería','Hamburgueseria','Burgers'),'Argentinian restaurant':('Cocina argentina','Cuina argentina','Argentinian'),'Fine dining restaurant':('Alta cocina','Alta cuina','Fine dining'),'Theatre':('Teatro','Teatre','Theatre'),'Social club':('Casino y ateneo','Casino i ateneu','Social club'),'Sports club':('Club deportivo','Club esportiu','Sports club'),'Hiking area':('Zona de excursiones','Zona d’excursions','Hiking area'),'Park':('Parque','Parc','Park'),'Beach':('Playa','Platja','Beach')}
def tr(es,ca,en): return E(f'{es}|{ca}|{en}',quote=True)
def T(d): return tr(d['es'],d['ca'],d['en'])
def cat(c): return tr(*CAT.get(c,(c,c,c)))
def biz(line):
    n,c,a,p,u,r,v=[x.strip() for x in line.split('|')]
    q=urllib.parse.quote(f'{n}, {a}')
    web=f'<a href="{E(u,quote=True)}" target="_blank" rel="noopener nofollow">Web</a>' if u else ''
    tel=f'<a href="tel:{E(p)}">{E(p[:3]+" "+p[3:6]+" "+p[6:8]+" "+p[8:10]+" "+p[10:])}</a>' if p else ''
    return (f'<article class="biz"><div class="r"><b>★ {float(r):.1f}</b><small>{int(v):,} <span data-t="{tr("opiniones","opinions","reviews")}"></span></small></div>'
            f'<div><h4>{E(n)}</h4><small class="c" data-t="{cat(c)}"></small><p>{E(a)}</p><nav>{tel}{web}'
            f'<a href="https://www.google.com/maps/search/?api=1&amp;query={q}" target="_blank" rel="noopener" data-t="{tr("Mapa","Mapa","Map")}"></a></nav></div></article>').replace(',',',') 
def logo(name,coast):
    w=60+len(name)*19
    icon=('<circle cx="16" cy="9" r="5"/><path d="M2 19q4 -4 9 0t10 0t9 0M2 25q4 -4 9 0t10 0t9 0"/>' if coast else '<path d="M2 25L13 6 24 25ZM18 15L22 10 30 25H21M9 14l4 2 4 -2"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w+70} 52" role="img" aria-label="{E(name)} Sí">'
            f'<circle cx="26" cy="26" r="24" fill="{"#dbf3f5" if coast else "#e8efd9"}"/><g transform="translate(10 10)" fill="none" stroke="{"#137789" if coast else "#507747"}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{icon}</g>'
            f'<text x="60" y="36" font-family="Georgia,serif" font-size="30" letter-spacing="-1.4" fill="#43243b">{E(name)} <tspan fill="#a33348" font-weight="bold">Sí</tspan></text></svg>')
MES={'es':'ene feb mar abr may jun jul ago sep oct nov dic','ca':'gen febr març abr maig juny jul ag set oct nov des','en':'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'}
def fd(iso):
    d=datetime.date.fromisoformat(iso[:10]); return '|'.join(f'{d.day} {MES[l].split()[d.month-1]}' for l in ('es','ca','en'))
WEBS=json.load(open(f'{GEN}/data/webs.json')) if os.path.exists(f'{GEN}/data/webs.json') else {}
FI=json.load(open(f'{GEN}/data/fiestas.json')) if os.path.exists(f'{GEN}/data/fiestas.json') else {}
def more_html(T_):
    xs=T_.get('more',[])
    if not xs: return ''
    return '<section class="wrap more2">'+''.join(f'<div class="mblk"><h3 class="sub" data-t="{T(x["t"])}"></h3><p data-t="{T(x["p"])}"></p></div>' for x in xs)+'</section>'
FL=json.load(open(f'{GEN}/data/festius.json')) if os.path.exists(f'{GEN}/data/festius.json') else {}
MESES=[('enero','gener','January'),('febrero','febrer','February'),('marzo','març','March'),('abril','abril','April'),('mayo','maig','May'),('junio','juny','June'),('julio','juliol','July'),('agosto','agost','August'),('septiembre','setembre','September'),('octubre','octubre','October'),('noviembre','novembre','November'),('diciembre','desembre','December')]
def fl_card(slug):
    ds=FL.get(slug)
    if not ds: return ''
    def f(d,i):
        y,m,dd=d.split('-'); n=MESES[int(m)-1][i]
        return (f'{int(dd)} de {n}' if i==0 else (f'{int(dd)} d’{n}' if n[0] in 'aeiouàèéíòóú' else f'{int(dd)} de {n}')) if i<2 else f'{n} {int(dd)}'
    j=lambda i,sep: sep.join(f(d,i) for d in ds)
    y=FL.get('_year','')
    return f'<div class="fcard"><span class="d" data-t="{tr("Calendario oficial "+str(y),"Calendari oficial "+str(y),"Official calendar "+str(y))}"></span><h4 data-t="{tr("Fiestas locales","Festes locals","Local holidays")}"></h4><p data-t="{tr("Días de fiesta local: "+j(0," y ")+". Suelen coincidir con la fiesta mayor y la del patrón.","Dies de festa local: "+j(1," i ")+". Solen coincidir amb la festa major i la del patró.","Local public holidays: "+j(2," and ")+". They usually match the main festival and the patron saint’s day.")}"></p></div>'
def fiestas_html(T_):
    xs=FI.get(T_['slug'],[]); fc=fl_card(T_['slug'])
    if not xs and not fc: return ''
    return f'<section class="wrap" id="fiestas"><div class="tag" data-t="Cada año|Cada any|Every year"></div><h2 data-t="{tr("Fiestas y tradiciones","Festes i tradicions","Festivals & traditions")}"></h2><div class="fgrid">'+''.join(f'<div class="fcard"><span class="d" data-t="{T(x["when"])}"></span><h4 data-t="{T(x["name"])}"></h4><p data-t="{T(x["d"])}"></p></div>' for x in xs)+fc+'</div></section>'

def agenda(slug):
    ev=AG.get('events',{}).get(slug,[])
    if not ev:
        me=json.load(open(f'{GEN}/towns/{slug}.json')); B=TOWNS.get(me.get('key',me['name']),{})
        def dist(k):
            try: t=json.load(open(f'{GEN}/towns/{k}.json')); o=TOWNS[t.get('key',t['name'])]; return (o['lat']-B['lat'])**2+(o['lon']-B['lon'])**2
            except Exception: return 9
        oth=sorted(((e,k) for k,v in AG.get('events',{}).items() if k!=slug for e in v),key=lambda z:(round(dist(z[1]),2),z[0]['start']))[:6]
        oth.sort(key=lambda z:z[0]['start'])
        head=f'<p class="muted" data-t="{tr("No hay actos de este municipio en la agenda cultural de las próximas semanas. Esto es lo más cercano en el Penedès:","No hi ha actes d’aquest municipi a l’agenda cultural de les properes setmanes. Això és el més proper al Penedès:","No events for this town in the cultural agenda for the coming weeks. Here is what is on elsewhere in the Penedès:")}"></p>'
        out=[]
        for e,k in oth:
            a,b=fd(e['start']),fd(e['end']); when=a if a==b else '|'.join(f'{x} – {y}' for x,y in zip(a.split('|'),b.split('|')))
            tn=json.load(open(f'{GEN}/towns/{k}.json'))['name'] if os.path.exists(f'{GEN}/towns/{k}.json') else k
            out.append(f'<a class="ev" href="{E(e["url"],quote=True)}" target="_blank" rel="noopener"><span class="d" data-t="{E(when,quote=True)}"></span><span><b>{E(e["title"])}</b><small>{E(tn)} · {E(e.get("place",""))}</small></span></a>')
        return head+''.join(out)
    out=[]
    for e in ev[:12]:
        a,b=fd(e['start']),fd(e['end']); when=a if a==b else '|'.join(f'{x} – {y}' for x,y in zip(a.split('|'),b.split('|')))
        out.append(f'<a class="ev" href="{E(e["url"],quote=True)}" target="_blank" rel="noopener"><span class="d" data-t="{E(when,quote=True)}"></span><span><b>{E(e["title"])}</b><small>{E(e.get("place",""))}</small></span></a>')
    return ''.join(out)
WWP=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','wwp.json')))
def wwp_url(es,en): return 'https://worldwinepedia.com/es/'+es+'/|https://worldwinepedia.com/es/'+es+'/|https://worldwinepedia.com/en/'+en+'/'
def wwp_html(T_):
    c=WWP['towns'].get(T_['slug'])
    if not c: return ''
    n=T_['name']; cards=''
    for w in c['w']:
        nm,a,b,d=WWP['wineries'][w]; u=wwp_url('bodegas/'+w,'wineries/'+w)
        cards+=(f'<a class="wwc" href="{u.split("|")[0]}" data-u="{u}" target="_blank" rel="noopener"><b>{E(nm)}</b>'
                f'<small data-t="{E(a+"|"+b+"|"+d,quote=True)}"></small><span data-t="Ficha en WorldWinePedia ↗|Fitxa a WorldWinePedia ↗|WorldWinePedia profile ↗"></span></a>')
    pills=''
    for k in c['t']:
        es,en,a,b,d=WWP['topics'][k]; u=wwp_url(es,en)
        pills+=f'<a class="pill alt" href="{u.split("|")[0]}" data-u="{u}" target="_blank" rel="noopener" data-t="{E(a+"|"+b+"|"+d,quote=True)}"></a>'
    h2=tr("Bodegas de "+n+" en WorldWinePedia","Cellers de "+n+" a WorldWinePedia","Wineries of "+n+" on WorldWinePedia") if c['w'] else tr("El vino de "+n+" en WorldWinePedia","El vi de "+n+" a WorldWinePedia","The wine of "+n+" on WorldWinePedia")
    return (f'<section class="wrap wwp" id="vino"><div class="tag" data-t="WorldWinePedia|WorldWinePedia|WorldWinePedia"></div><h2 data-t="{h2}"></h2>'
            f'<p class="lead" data-t="{tr("Historia, viñedos y vinos explicados en la enciclopedia del vino WorldWinePedia.","Història, vinyes i vins explicats a l’enciclopèdia del vi WorldWinePedia.","History, vineyards and wines explained in the WorldWinePedia wine encyclopedia.")}"></p>'
            + (f'<div class="wwg">{cards}</div>' if cards else '') + f'<div class="row">{pills}</div></section>')
SEO=json.load(open(f'{GEN}/data/seo_titles.json')) if os.path.exists(f'{GEN}/data/seo_titles.json') else {}
DEMO=json.load(open(f'{GEN}/data/demografia.json')) if os.path.exists(f'{GEN}/data/demografia.json') else {}
def _n(x,l): return f'{x:,}'.replace(',', ',' if l==2 else '.')
def _d(x,l): return (f'{x:.1f}' if l==2 else f'{x:.1f}'.replace('.',','))
def demo_html(T_):
    d=DEMO.get(T_.get('key',T_['name']))
    if not d: return ''
    n=T_['name']; P=DEMO['_penedes']
    def tile(v,lab): return f'<div class="dt"><b data-t="{v}"></b><span data-t="{lab}"></span></div>'
    ch=round(100*(d['pop']-d['p2015'])/d['p2015'],1) if d.get('p2015') else None
    tiles=tile(tr(_n(d['pop'],0),_n(d['pop'],1),_n(d['pop'],2)),tr("habitantes (padrón 2025)","habitants (padró 2025)","inhabitants (2025 register)"))
    if ch is not None:
        sg='+' if ch>=0 else '−'; a=abs(ch)
        tiles+=tile(tr(sg+_d(a,0)+' %',sg+_d(a,1)+' %',sg+_d(a,2)+'%'),tr("en los últimos 10 años","en els darrers 10 anys","over the last 10 years"))
    if d.get('area'):
        tiles+=tile(tr(_d(d['area'],0)+' km²',_d(d['area'],1)+' km²',_d(d['area'],2)+' km²'),tr("de superficie","de superfície","area"))
        tiles+=tile(tr(_n(d['dens'],0),_n(d['dens'],1),_n(d['dens'],2)),tr("hab./km²","hab./km²","people per km²"))
    tiles+=tile(tr(_d(d['age'],0),_d(d['age'],1),_d(d['age'],2)),tr("años de edad media","anys d’edat mitjana","average age"))
    tiles+=tile(tr(_d(d['f'],0)+' %',_d(d['f'],1)+' %',_d(d['f'],2)+'%'),tr("son mujeres","són dones","are women"))
    ser=d['ser']; mx=max(v for _,v in ser); W=640; H=200; bw=W/len(ser)
    bars=''.join(f'<g><rect x="{i*bw+8:.0f}" y="{H-24-(v/mx)*(H-56):.0f}" width="{bw-16:.0f}" height="{(v/mx)*(H-56):.0f}" rx="4" fill="{"#7a1f3d" if y=="2025" else "#c9a7b4"}"/><text x="{i*bw+bw/2:.0f}" y="{H-24-(v/mx)*(H-56)-6:.0f}" text-anchor="middle" font-size="12" fill="#333">{_n(v,1)}</text><text x="{i*bw+bw/2:.0f}" y="{H-6}" text-anchor="middle" font-size="12" fill="#666">{y}</text></g>' for i,(y,v) in enumerate(ser))
    svg=f'<svg class="dchart" viewBox="0 0 {W} {H}" role="img" aria-label="Población {E(n)} 1900-2025">{bars}</svg>'
    ages=f'<div class="dage"><span style="width:{d["a0"]}%;background:#e3b448"></span><span style="width:{d["a1564"]}%;background:#c9a7b4"></span><span style="width:{d["a65"]}%;background:#7a1f3d"></span></div>'
    leg=(f'<ul class="dleg"><li><i style="background:#e3b448"></i><span data-t="{tr("0-14 años: "+_d(d["a0"],0)+" %","0-14 anys: "+_d(d["a0"],1)+" %","Aged 0-14: "+_d(d["a0"],2)+"%")}"></span></li>'
         f'<li><i style="background:#c9a7b4"></i><span data-t="{tr("15-64 años: "+_d(d["a1564"],0)+" %","15-64 anys: "+_d(d["a1564"],1)+" %","Aged 15-64: "+_d(d["a1564"],2)+"%")}"></span></li>'
         f'<li><i style="background:#7a1f3d"></i><span data-t="{tr("65 años o más: "+_d(d["a65"],0)+" % (80 o más: "+_d(d["a80"],0)+" %)","65 anys o més: "+_d(d["a65"],1)+" % (80 o més: "+_d(d["a80"],1)+" %)","65 and over: "+_d(d["a65"],2)+"% (80 and over: "+_d(d["a80"],2)+"%)")}"></span></li></ul>')
    cmp=tr(f"Media de los 41 municipios del Penedès: {_d(P['age'],0)} años de edad media y {_d(P['a65'],0)} % de mayores de 65.",f"Mitjana dels 41 municipis del Penedès: {_d(P['age'],1)} anys d’edat mitjana i {_d(P['a65'],1)} % de més grans de 65.",f"Average for the 41 Penedès towns: {_d(P['age'],2)} years of average age and {_d(P['a65'],2)}% aged 65 and over.")
    return (f'<section class="wrap demo" id="poblacion"><div class="tag" data-t="Demografía|Demografia|Demographics"></div><h2 data-t="{tr("Población de "+n,"Població de "+n,"Population of "+n)}"></h2>'
            f'<div class="dtiles">{tiles}</div><div class="dgrid"><div><h3 class="sub" data-t="{tr("Evolución desde 1900","Evolució des del 1900","Population since 1900")}"></h3>{svg}</div>'
            f'<div><h3 class="sub" data-t="{tr("Población por edades (2026)","Població per edats (2026)","Population by age (2026)")}"></h3>{ages}{leg}<p class="muted" data-t="{cmp}"></p></div></div>'
            f'<p class="muted"><span data-t="Fuentes|Fonts|Sources"></span>: <span data-t="{tr("padrón municipal del INE (vía Wikidata); edades y sexo, registro central de población del CatSalut (Generalitat de Catalunya).","padró municipal de l’INE (via Wikidata); edats i sexe, registre central de població del CatSalut (Generalitat de Catalunya).","INE municipal register (via Wikidata); age and sex, CatSalut central population register (Government of Catalonia).")}"></span></p></section>')
def annex_html(T_):
    out=''
    for p in sorted(glob.glob(f'{GEN}/annex/*.json')):
        if p.endswith('.img.json'): continue
        A=json.load(open(p))
        if A.get('parent')!=T_['slug']: continue
        a=A['slug']; n=A['name']
        out+=(f'<section class="wrap" id="{a}"><a class="extban" href="/{T_["slug"]}/{a}/" style="background-image:linear-gradient(90deg,#2a1424f2 0%,#2a1424c4 48%,#2a142433 100%),url(/img/{a}/hero.jpg)"><div class="in">'
              f'<div class="tag" data-t="{tr("Pueblo de "+T_["name"],"Poble de "+T_["name"],"Village of "+T_["name"])}"></div>'
              f'<h2 data-t="{tr("Descubre","Descobreix","Discover")}"></h2><div class="dom">{E(n)}</div><p data-t="{T(A["intro"])}"></p>'
              f'<span class="btn"><span data-t="{tr("Historia, monumentos y fiestas","Història, monuments i festes","History, monuments and festivals")}"></span> →</span></div></a></section>')
    return out
def ext_btn(T_):
    x=T_.get('ext')
    if not x: return ''
    return (f'<p><a class="extcta" href="{E(x["url"],quote=True)}" rel="noopener"><span data-t="{tr("Guía completa en","Guia completa a","Full guide at")}"></span> <b>{E(x["label"])}</b> →</a></p>')
def ext_html(T_):
    x=T_.get('ext')
    if not x: return ''
    s=T_['slug']; f=T_['sights'][0]; u=E(x["url"],quote=True); n=T_["name"]
    return (f'<section class="wrap" id="guia"><a class="extban" href="{u}" rel="noopener" style="background-image:linear-gradient(90deg,#2a1424f2 0%,#2a1424c4 48%,#2a142433 100%),url(/img/{s}/{f["key"]}.jpg)"><div class="in">'
            f'<div class="tag" data-t="{tr("Guía propia","Guia pròpia","Dedicated guide")}"></div>'
            f'<h2 data-t="{tr("Toda la información de "+n+" está en","Tota la informació de "+n+" és a","Everything about "+n+" is on")}"></h2>'
            f'<div class="dom">{E(x["label"])}</div><p data-t="{T(x["d"])}"></p>'
            f'<span class="btn"><span data-t="{tr("Abrir la guía","Obrir la guia","Open the guide")}"></span> {E(x["label"])} →</span></div></a></section>')
SALUD=json.load(open(f'{GEN}/data/salud.json'))
def tel_a(t):
    t=(t or '').replace(' ','').replace('+34','')
    return f' · <a href="tel:+34{t}">{t[:3]} {t[3:6]} {t[6:]}</a>' if t else ''
def services(T_,base):
    s=T_['slug']; d=SALUD.get(s,{'abs':None,'prov':'BARCELONA','farm':[],'cap':[]})
    bcn=d['prov']=='BARCELONA'
    guard=('https://www.farmaguia.net/','Farmaguia · COFB') if bcn else ('https://www.coft.cat/','COFT · Col·legi de Farmacèutics de Tarragona')
    farm=''.join(f'<li><b>{E(f["n"])}</b>{" <small>("+tr("botiquín","farmaciola","first-aid point")+")</small>" if f["t"]=="Farmaciola" else ""}<br><span>{E(f["a"])}</span>{tel_a(f["tel"])}</li>' for f in d['farm'])
    if not farm: farm=f'<li data-t="{tr("No hay farmacia en el municipio: consulta la más cercana en el enlace de guardias.","No hi ha farmàcia al municipi: consulta la més propera a l’enllaç de guàrdies.","No pharmacy in the village: check the nearest one with the duty link.")}"></li>'
    cap=''.join(f'<li><b>{E(c["n"])}</b><br><span>{E(c["a"])}</span>{tel_a(c["tel"])}</li>' for c in d['cap'])
    absn=f'<p class="muted"><span data-t="Área básica de salud|Àrea bàsica de salut|Primary care area"></span>: <b>{E(d["abs"])}</b></p>' if d['abs'] else ''
    if not cap: cap=f'<li data-t="{tr("Atención primaria en el CAP de referencia de su área básica de salud.","Atenció primària al CAP de referència de la seva àrea bàsica de salut.","Primary care at the reference CAP of its health area.")}"></li>'
    return f"""<section class="band" id="util"><div class="wrap"><div class="tag" data-t="Útil|Útil|Useful"></div><h2 data-t="{tr("Tiempo, farmacias y salud","Temps, farmàcies i salut","Weather, pharmacies & health")}"></h2>
<h3 class="sub" data-t="{tr("Previsión del tiempo","Previsió del temps","Weather forecast")}"></h3><div class="wx" id="wx" data-lat="{base["lat"]:.4f}" data-lon="{base["lon"]:.4f}"><p class="muted" data-t="Cargando…|Carregant…|Loading…"></p></div>
<script src="/wx.js" defer></script><p class="muted"><span data-t="Fuente|Font|Source"></span>: <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a></p>
<div class="svc"><div><h3 class="sub" data-t="Farmacias|Farmàcies|Pharmacies"></h3><ul class="svcl">{farm}</ul>
<a class="pill" href="{guard[0]}" target="_blank" rel="noopener" data-t="{tr("Farmacias de guardia hoy →","Farmàcies de guàrdia avui →","On-duty pharmacies today →")}"></a>
<p class="muted"><span data-t="Guardias|Guàrdies|Duty rota"></span>: {E(guard[1])}. <span data-t="{tr("Listado oficial: Departament de Salut (establiments sanitaris autoritzats).","Llistat oficial: Departament de Salut (establiments sanitaris autoritzats).","Official list: Catalan Health Department (authorised establishments).")}"></span></p></div>
<div><h3 class="sub" data-t="{tr("Centros de salud públicos","Centres de salut públics","Public health centres")}"></h3>{absn}<ul class="svcl">{cap}</ul>
<p class="sos"><a href="tel:061">061</a> <span data-t="{tr("CatSalut Respon, 24 h","CatSalut Respon, 24 h","CatSalut Respon, 24 h")}"></span> · <a href="tel:112">112</a> <span data-t="Emergencias|Emergències|Emergencies"></span></p></div></div></div></section>
"""
CSS=open(f'{GEN}/town.css').read()+open(f'{GEN}/dir.css').read()
def page(T_):
    s=T_['slug']; base=TOWNS[T_.get('key',T_['name'])]; coast=base['coast']; img=json.load(open(f'{GEN}/towns/{s}.img.json'))
    upd=AG.get('updated','')
    sights=''.join(f'<figure class="sight"><img src="/img/{s}/{x["key"]}.jpg" alt="" loading="lazy" width="800" height="560"><figcaption><h4 data-t="{T(x["name"])}"></h4><p data-t="{T(x["d"])}"></p></figcaption></figure>' for x in T_['sights'])
    hotels=''.join(biz(x) for x in T_.get('hotel',[]))
    near=T_.get('near',[])
    nearh=(f'<h3 class="sub" data-t="{tr("Cerca, en "+T_.get("near_town","municipios vecinos"),"A prop, a "+T_.get("near_town","municipis veïns"),"Nearby, in "+T_.get("near_town","neighbouring towns"))}"></h3><div class="list">'+''.join(biz(x) for x in near)+'</div>') if near else ''
    credits=' · '.join(f'<a href="{E(m["page"],quote=True)}" target="_blank" rel="noopener">{E(m["artist"] or "Wikimedia Commons")}</a> ({E(m["lic"])})' for m in img.values())
    idx=base['idescat']
    return f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(SEO.get(s, T_["name"]+" (Penedès): qué ver, dónde comer y dormir"))} · Penedès Sí</title><meta name="description" content="{E(T_["intro"]["es"])}">
<link rel="icon" href="/{s}/logo.svg"><link rel="canonical" href="https://penedes.si/{s}/"><meta property="og:title" content="{E(T_["name"])} · Penedès Sí"><meta property="og:image" content="https://penedes.si/img/{s}/hero.jpg"><script type="application/ld+json">{LD(s,T_)}</script>
<style>{CSS}</style>
<header class="wrap"><a class="brand" href="/">Penedès <b>Sí</b></a><nav><a href="#ver" data-t="Qué ver|Què veure|Sights"></a><a href="#comer" data-t="Comer|Menjar|Eat"></a><a href="#dormir" data-t="Dormir|Dormir|Stay"></a><a href="#poblacion" data-t="Población|Població|Population"></a><a href="#agenda" data-t="Agenda|Agenda|What’s on"></a><a class="gai" href="https://guias.ai/?origen=penedes.si" data-t="Guias.ai · Para empresas|Guias.ai · Per a empreses|Guias.ai · For businesses"></a></nav><select id="lang" aria-label="Idioma"><option>ES</option><option>CA</option><option>EN</option></select></header>
<main><div class="hero" style="background-image:linear-gradient(90deg,#2a1424cc,#2a142455 55%,#0000),url(/img/{s}/hero.jpg)"><div class="wrap">
<img class="logo" src="/{s}/logo.svg" alt="{E(T_["name"])} Sí" width="300" height="52">
<div class="tag"><a href="/" data-t="Penedès|Penedès|Penedès"></a> / <span data-t="{tr("Alt Penedès","Alt Penedès","Alt Penedès") if base.get("alt") else tr("Baix Penedès","Baix Penedès","Baix Penedès")}"></span></div>
<h1>{E(T_["name"])}</h1><p data-t="{T(T_["intro"])}"></p>{ext_btn(T_)}</div></div>
<section class="wrap two"><div><div class="tag" data-t="Breve historia|Breu història|A short history"></div><h2 data-t="{tr("Un poco de historia","Una mica d’història","A little history")}"></h2></div><p class="lead" data-t="{T(T_["hist"])}"></p></section>{more_html(T_)}{fiestas_html(T_)}{wwp_html(T_)}
{annex_html(T_)}{ext_html(T_)}<section class="wrap" id="ver"><div class="tag" data-t="Imprescindibles|Imprescindibles|Must-sees"></div><h2 data-t="{tr("Qué ver en "+T_["name"],"Què veure a "+T_["name"],"What to see in "+T_["name"])}"></h2><div class="sights">{sights}</div></section>
<section class="band" id="comer"><div class="wrap"><div class="tag" data-t="Los mejor valorados|Els més ben valorats|Top rated"></div><h2 data-t="Dónde comer|On menjar|Where to eat"></h2><div class="list">{"".join(biz(x) for x in T_["rest"])}</div></div></section>
<section class="wrap" id="dormir"><div class="tag" data-t="Alojamiento|Allotjament|Accommodation"></div><h2 data-t="Dónde dormir|On dormir|Where to stay"></h2>{'<div class="list">'+hotels+'</div>' if hotels else ''}{nearh}{'' if hotels or nearh else '<p class="note" data-t="No hay hoteles destacados dentro del municipio: la oferta más cercana está en los pueblos vecinos de la costa.|No hi ha hotels destacats dins el municipi: l&#39;oferta més propera és als pobles veïns de la costa.|There are no notable hotels within the town: the nearest are in the neighbouring coastal towns."></p>'}</section>
<section class="band" id="negocios"><div class="wrap"><div class="tag" data-t="Comercio y experiencias|Comerç i experiències|Shops & experiences"></div><h2 data-t="Negocios destacados|Negocis destacats|Local favourites"></h2><div class="list">{"".join(biz(x) for x in T_.get("biz",[]))}</div>
<p class="muted" data-t="{tr("Valoraciones y número de opiniones de Google Maps. Selección por nota y volumen de opiniones.","Valoracions i nombre d’opinions de Google Maps. Selecció per nota i volum d’opinions.","Ratings and review counts from Google Maps. Chosen by score and number of reviews.")}"></p></div></section>
<section class="wrap" id="agenda"><div class="tag" data-t="{tr("Se actualiza cada semana","S’actualitza cada setmana","Updated weekly")}"></div><h2 data-t="{tr("Agenda en "+T_["name"],"Agenda a "+T_["name"],"What’s on in "+T_["name"])}"></h2><div class="agenda">{agenda(s)}</div>
<p class="muted"><span data-t="Fuente|Font|Source"></span>: <a href="https://agenda.cultura.gencat.cat/" target="_blank" rel="noopener" data-t="Agenda cultural de Catalunya|Agenda cultural de Catalunya|Catalonia cultural agenda"></a>{(" · <a href=\""+WEBS[s]+"\" target=\"_blank\" rel=\"noopener\">Ajuntament</a>") if WEBS.get(s) else ""}{" · Diputació de Barcelona" if base.get("alt") else ""}{" · "+upd if upd else ""}</p></section>
{demo_html(T_)}{services(T_,base)}<section class="wrap row more"><a class="pill" href="https://www.idescat.cat/emex/?id={idx}" target="_blank" rel="noopener">Idescat →</a><a class="pill alt" href="/" data-t="← Los 41 municipios|← Els 41 municipis|← All 41 towns"></a></section></main>
{FO}<small><span data-t="Fotos|Fotos|Photos"></span>: {credits}</small>{FC}
<script>
let l=Math.max(0,['es','ca','en'].indexOf(new URLSearchParams(location.search).get('lang')||localStorage.ml||'es'))
const t=s=>s.split('|')[l]
function translate(){{document.documentElement.lang=['es','ca','en'][l];document.querySelectorAll('[data-t]').forEach(x=>x.textContent=t(x.dataset.t));document.querySelectorAll('[data-u]').forEach(x=>x.href=t(x.dataset.u));document.getElementById('lang').selectedIndex=l;localStorage.ml=['es','ca','en'][l]}}
document.getElementById('lang').onchange=e=>{{l=e.target.selectedIndex;translate()}}
translate()
</script><script src="/lang.js"></script></html>'''
if __name__=='__main__':
    args=sys.argv[1:] or [os.path.basename(p)[:-5] for p in glob.glob(f'{GEN}/towns/*.json') if not p.endswith('.img.json')]
    for s in args:
        T_=json.load(open(f'{GEN}/towns/{s}.json')); os.makedirs(f'{ROOT}/{s}',exist_ok=True)
        h_=page(T_)
        if T_.get('ext'):
            import re as _re
            h_=_re.sub(r'<section class="wrap" id="ver">.*?(?=<section class="wrap" id="agenda">)','',h_,flags=_re.S)
            h_=h_.replace('<a href="#ver" data-t="Qué ver|Què veure|Sights"></a><a href="#comer" data-t="Comer|Menjar|Eat"></a><a href="#dormir" data-t="Dormir|Dormir|Stay"></a>','<a href="#guia" data-t="Guía completa|Guia completa|Full guide"></a>')
        open(f'{ROOT}/{s}/index.html','w').write(h_)
        open(f'{ROOT}/{s}/logo.svg','w').write(logo(T_['name'],TOWNS[T_.get('key',T_['name'])]['coast']))
        print('ok',s)
    # lista de fichas publicadas para la portada
    pub=sorted(os.path.basename(p)[:-5] for p in glob.glob(f'{GEN}/towns/*.json') if not p.endswith('.img.json'))
    open(f'{ROOT}/municipios.js','w').write('window.PAGES='+json.dumps({(lambda j:j.get("key",j["name"]))(json.load(open(f"{GEN}/towns/{p}.json"))):p for p in pub},ensure_ascii=False)+'\n')
    # Municipios con directorio completo (_gen/dir/<slug>.txt): secciones enlazadas a fichas
    import re
    sys.path.insert(0,GEN)
    import dirdata,dirpages
    for s in args:
        if not os.path.exists(f'{GEN}/dir/{s}.txt') or json.load(open(f'{GEN}/towns/{s}.json')).get('ext'): continue
        T_=json.load(open(f'{GEN}/towns/{s}.json')); name=T_['name']; items=dirdata.load(s)
        n=dirpages.build(s,name,items)
        out=[]
        for i,(k,es,ca,en) in enumerate(dirdata.SECTIONS):
            xs=[x for x in items if x['sec']==k]
            if not xs:
                if k=='dormir': out.append(f'<section id="dormir"><div class="wrap"><h2 data-t="Dónde dormir|On dormir|Where to stay"></h2><p class="note" data-t="{tr("No hay hoteles con buenas valoraciones dentro del municipio: la oferta más cercana está en los pueblos vecinos.","No hi ha hotels amb bones valoracions dins del municipi: l’oferta més propera és als pobles veïns.","There are no well-rated hotels within the town itself: the nearest are in neighbouring towns.")}"></p></div></section>')
                continue
            cards=''.join(dirpages.card(s,x) for x in xs[:9])
            more=f'<p class="secmore"><a class="pill alt" href="/{s}/directorio/#{k}" data-t="{tr("Ver los "+str(len(xs))+" →","Veure’ls tots ("+str(len(xs))+") →","See all "+str(len(xs))+" →")}"></a></p>' if len(xs)>9 else ''
            anchor={'comer':'comer','dormir':'dormir'}.get(k,k)
            out.append(f'<section class="{"band" if len(out)%2==0 else ""}" id="{anchor}"><div class="wrap"><div class="tag" data-t="Los mejor valorados|Els més ben valorats|Top rated"></div><h2 data-t="{tr(es,ca,en)}"></h2><div class="dgrid">{cards}</div>{more}</div></section>')
        out.append(f'<section class="wrap row more"><a class="pill" href="/{s}/directorio/" data-t="{tr("Directorio completo: "+str(n)+" negocios →","Directori complet: "+str(n)+" negocis →","Full directory: "+str(n)+" places →")}"></a> <span style="display:inline-flex;gap:12px;align-items:center;flex-wrap:wrap"><span data-t="¿Tu negocio no aparece?|El teu negoci no hi surt?|Is your business missing?" style="color:#555"></span><a class="pill alt" href="/anade-tu-negocio/?m={s}" data-t="Añádelo gratis →|Afegeix-lo gratis →|Add it for free →"></a></span></section>')
        h=open(f'{ROOT}/{s}/index.html').read()
        h=re.sub(r'<section class="band" id="comer">.*?(?=<section class="wrap" id="agenda">)',lambda m:''.join(out),h,flags=re.S)
        h=h.replace('<a href="#dormir" data-t="Dormir|Dormir|Stay"></a>','<a href="#dormir" data-t="Dormir|Dormir|Stay"></a><a href="/'+s+'/directorio/" data-t="Directorio|Directori|Directory"></a>')
        open(f'{ROOT}/{s}/index.html','w').write(h)
        print('dir',s,n)
    import postfix; postfix.run()

if __name__ == '__main__':
    # Bloque de enlaces a prevenir.si (seguros y prevención) en las páginas que encajan
    import sys as _s_pv; _s_pv.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import red_prevenir; red_prevenir.apply('penedes.si', ROOT)
