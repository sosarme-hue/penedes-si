# Buscador universal del Penedès: genera /buscar/index.json (índice) y /buscar/ (página estática con JavaScript).
# Incluye municipios, negocios del directorio, monumentos y lugares, playas, escapadas, artículos del blog, agenda y categorías.
# Uso: python3 _gen/search.py   (después de build.py, blog.py, escapadas.py y categorias.py)
import os, sys, json, glob, html, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dirpages import tr
import dirdata, blog, categorias as C
E = html.escape
GEN, ROOT = blog.GEN, blog.ROOT
T = blog.TOWNS
idx = []
def add(t, n, d, u, tw='', k='', img=''):
    idx.append({'t': t, 'n': n, 'd': d, 'u': u, 'w': tw, 'k': k, **({'i': img} if img else {})})

for s, j in T.items():
    add('m', j['name'], j['intro']['es'], f'/{s}/', s, ' '.join([j['intro']['ca'], j['intro']['en'], 'municipio municipi town pueblo poble']), f'/img/{s}/hero.jpg')
for p in glob.glob(f'{GEN}/annex/*.json'):
    if p.endswith('.img.json'): continue
    a = json.load(open(p)); add('m', a['name'], a['intro']['es'], f'/{a["parent"]}/{a["slug"]}/', a['parent'], a['intro']['en'] + ' pueblo poble village', f'/img/{a["slug"]}/hero.jpg')
SECN = {k: (es, ca, en) for k, es, ca, en in dirdata.SECTIONS}
for s in T:
    for x in C.DIR[s]:
        add('n', x['name'], ' · '.join([x['lab'][0], x['addr']]), f'/{s}/directorio/{x["slug"]}/', s,
            ' '.join(list(x['lab'][1:]) + list(SECN[x['sec']]) + [x['type'], x['sec']]))
        idx[-1]['r'] = x['rating']; idx[-1]['v'] = x['votes']; idx[-1]['s'] = x['sec']
for s, j in T.items():
    if j.get('ext'): continue
    for x in j['sights']:
        n = x['name']['es']; typ = 'p' if n in C.BEACH else ('v' if n in C.NATURE else ('b' if n in C.WINE else 'h'))
        kw = {'p': 'playa platja beach mar', 'v': 'naturaleza natura nature senderismo hiking ruta mirador', 'b': 'enoturismo vino vi wine viñedos vinyes cava bodega', 'h': 'monumento monument patrimonio patrimoni heritage historia'}[typ]
        add(typ, n, x['d']['es'], f'/{s}/#ver', s, ' '.join([x['name']['ca'], x['name']['en'], x['d']['ca'], x['d']['en'], kw]), f'/img/{s}/{x["key"]}.jpg')
import escapadas
for r in escapadas.R:
    add('e', r['title']['es'], r['sub']['es'], f'/escapadas/{r["slug"]}/', '', ' '.join([r['title']['ca'], r['title']['en'], r['sub']['en'], 'escapada ruta route itinerario'] + [T[t]['name'] for t, _ in r['stops']]), '/' + escapadas.cover(r))
for f in sorted(glob.glob(f'{GEN}/blog/posts/*.json')):
    try: p = json.load(open(f))
    except Exception: continue
    slug = p.get('slug') or os.path.basename(f)[:-5]
    add('a', p['title']['es'], p['lead']['es'], f'/blog/{slug}/', p.get('town', ''), ' '.join([p['title']['ca'], p['title']['en'], 'blog artículo article post']), '/' + p.get('img', '') if p.get('img') else '')
today = datetime.date.today().isoformat()
for s, l in C.AG.items():
    if s not in T: continue
    for e in l:
        if (e.get('end') or e['start']) < today: continue
        add('g', e['title'], f'{C.fdate(e["start"], e.get("end"))} · {e.get("place") or ""}', e.get('url') or f'/{s}/#agenda', s, 'agenda evento acte event ' + e['start'])
        idx[-1]['dt'] = e['start']
for c in C.CATS:
    add('c', c['es'], c['d'][0], c.get('href') or f'/categorias/{c["slug"]}/', '', ' '.join([c['ca'], c['en'], c['d'][1], c['d'][2]]))
os.makedirs(f'{ROOT}/buscar', exist_ok=True)
json.dump({'towns': {s: T[s]['name'] for s in T}, 'items': idx}, open(f'{ROOT}/buscar/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))

TYP = [('', 'Todo', 'Tot', 'All'), ('m', 'Municipios', 'Municipis', 'Towns'), ('n', 'Negocios', 'Negocis', 'Businesses'), ('h', 'Monumentos', 'Monuments', 'Monuments'),
       ('b', 'Vino', 'Vi', 'Wine'), ('p', 'Playas', 'Platges', 'Beaches'), ('v', 'Naturaleza', 'Natura', 'Nature'), ('e', 'Escapadas', 'Escapades', 'Day trips'),
       ('a', 'Artículos', 'Articles', 'Articles'), ('g', 'Agenda', 'Agenda', 'Events'), ('c', 'Categorías', 'Categories', 'Categories')]
SCSS = ('.sbox{display:flex;gap:8px;margin:16px 0}.sbox input{flex:1;min-width:0;font:inherit;font-size:18px;padding:14px 18px;border:2px solid #d9c9b8;border-radius:999px;outline:none}.sbox input:focus{border-color:#5a1530}'
        '.sbox select{font:inherit;padding:10px 14px;border:1px solid #d9c9b8;border-radius:999px;background:#fff;max-width:45%}#cnt{color:#666;margin:6px 0 12px}@media(max-width:640px){.sbox{flex-wrap:wrap}.sbox input{flex-basis:100%}.sbox select{max-width:100%;width:100%}}'
        '.res{display:grid;gap:10px}.rr{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid #eadfcd;border-radius:14px;padding:10px 14px;text-decoration:none;color:inherit}.rr img{width:72px;height:54px;object-fit:cover;border-radius:8px;flex:none}'
        '.rr .ty{font:700 11px system-ui;letter-spacing:1px;text-transform:uppercase;color:#136563}.rr b{display:block}.rr small{color:#555}.rr .st{margin-left:auto;font-weight:700;color:#5a1530;white-space:nowrap}')
chips = ''.join(f'<button data-y="{k}"{" class=on" if not k else ""} data-t="{tr(es, ca, en)}"></button>' for k, es, ca, en in TYP)
JS = r'''<script>
(function(){const q=document.getElementById('q'),tw=document.getElementById('tw'),out=document.getElementById('res'),cnt=document.getElementById('cnt');let D=null,Y='';
const N=s=>(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/·/g,'.');
const TY={m:['Municipio','Municipi','Town'],n:['Negocio','Negoci','Business'],h:['Monumento','Monument','Monument'],b:['Vino','Vi','Wine'],p:['Playa','Platja','Beach'],v:['Naturaleza','Natura','Nature'],e:['Escapada','Escapada','Day trip'],a:['Artículo','Article','Article'],g:['Agenda','Agenda','Event'],c:['Categoría','Categoria','Category']};
const L=()=>Math.max(0,['es','ca','en'].indexOf(document.documentElement.lang));
fetch('/buscar/index.json').then(r=>r.json()).then(j=>{D=j;D.items.forEach(x=>x._=N(x.n+' '+x.d+' '+x.k+' '+(j.towns[x.w]||'')));
 const o=Object.entries(j.towns).sort((a,b)=>a[1].localeCompare(b[1],'ca'));tw.insertAdjacentHTML('beforeend',o.map(([s,n])=>`<option value="${s}">${n}</option>`).join(''));
 const p=new URLSearchParams(location.search);if(p.get('q'))q.value=p.get('q');if(p.get('m'))tw.value=p.get('m');run()});
function esc(s){return (s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function run(){if(!D)return;const w=N(q.value).split(/\s+/).filter(Boolean),m=tw.value;
 let r=D.items.filter(x=>(!Y||x.t===Y)&&(!m||x.w===m)&&w.every(t=>x._.includes(t)));
 const rank=x=>{const n=N(x.n);let s=0;w.forEach(t=>{if(n.startsWith(t))s+=40;else if(n.includes(t))s+=20});return s+({m:30,c:25,e:15}[x.t]||0)+(x.v?Math.min(x.v,2000)/200*(x.r||0)/5:0)};
 if(!w.length&&!m&&!Y){out.innerHTML='';cnt.textContent=['Escribe algo o elige un municipio: por ejemplo «bodega», «playa», «castillo» o «pizza».','Escriu alguna cosa o tria un municipi: per exemple «celler», «platja», «castell» o «pizza».','Type something or pick a town: for example “winery”, “beach”, “castle” or “pizza”.'][L()];return}
 r.sort((a,b)=>rank(b)-rank(a));const tot=r.length;r=r.slice(0,300);
 cnt.textContent=[tot+' resultados',tot+' resultats',tot+' results'][L()]+(tot>300?[' (se muestran 300)',' (se’n mostren 300)',' (showing 300)'][L()]:'');
 const P=self.PFX||'',U=u=>u.startsWith('/')&&!u.startsWith('/img/')?P+u:u;out.innerHTML=r.map(x=>`<a class="rr" href="${esc(U(x.u))}"${x.u.startsWith('http')?' target="_blank" rel="noopener"':''}>${x.i?`<img src="${esc(x.i)}" alt="" loading="lazy">`:''}<span><span class="ty">${TY[x.t][L()]}${x.w&&D.towns[x.w]?' · '+esc(D.towns[x.w]):''}</span><b>${esc(x.n)}</b><small>${esc((x.d||'').slice(0,140))}</small></span>${x.r?`<span class="st">★ ${x.r.toFixed(1)}</span>`:''}</a>`).join('')}
 let tm;q.oninput=()=>{clearTimeout(tm);tm=setTimeout(run,120)};tw.onchange=run;
 document.querySelectorAll('#ty button').forEach(b=>b.onclick=()=>{document.querySelectorAll('#ty button').forEach(x=>x.classList.toggle('on',x===b));Y=b.dataset.y;run()});
 new MutationObserver(run).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});q.focus()})();
</script>'''
body = (f'<section class="wrap"><nav class="crumbs"><a href="/">Penedès</a> / <span data-t="Buscar|Cercar|Search"></span></nav>'
        f'<h1 data-t="{tr("Buscar en el Penedès", "Cercar al Penedès", "Search the Penedès")}"></h1>'
        f'<p class="lead" data-t="{tr("Municipios, negocios, bodegas, monumentos, playas, escapadas, artículos y agenda en un solo buscador.", "Municipis, negocis, cellers, monuments, platges, escapades, articles i agenda en un sol cercador.", "Towns, businesses, wineries, monuments, beaches, day trips, articles and events in one search.")}"></p>'
        f'<form class="sbox" onsubmit="return false"><input id="q" type="search" autocomplete="off" aria-label="Buscar" placeholder="bodega, playa, castillo, pizza…"><select id="tw" aria-label="Municipio"><option value="" data-t="Todos los municipios|Tots els municipis|All towns"></option></select></form>'
        f'<div class="chips" id="ty">{chips}</div><p id="cnt"></p><div class="res" id="res"></div></section>{JS}')
open(f'{ROOT}/buscar/index.html', 'w').write(blog.shell('Buscador del Penedès: municipios, bodegas, restaurantes y más · Penedès Sí', 'Busca municipios, negocios, bodegas, monumentos, playas, escapadas, artículos y agenda del Penedès.', '/buscar/', body).replace('</style>', C.CCSS + SCSS + '</style>', 1))
print('buscar', len(idx), {k: sum(1 for x in idx if x['t'] == k) for k in 'mnhbpvegac'})
