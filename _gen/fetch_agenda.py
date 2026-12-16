# Agenda semanal: actos de los próximos 45 días en la comarca del Penedès, desde la
# Agenda cultural de Catalunya (datos abiertos de la Generalitat). Guarda data/agenda.json.
# Uso: python3 _gen/fetch_agenda.py && python3 _gen/build.py
import json,os,datetime,urllib.request,urllib.parse,re
GEN=os.path.dirname(os.path.abspath(__file__))
today=datetime.date.today(); lim=today+datetime.timedelta(days=75)
w=f"(comarca_i_municipi like '%/alt-penedes/%' OR comarca_i_municipi like '%/baix-penedes/%') AND data_fi>='{today}' AND data_inici<='{lim}'"
u='https://analisi.transparenciacatalunya.cat/resource/rhpv-yr4f.json?$limit=2000&$where='+urllib.parse.quote(w)
d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'PenedesSi agenda (+https://penedes.si)'}),timeout=90))
ev={}
for x in d:
    slug=x.get('comarca_i_municipi','').rsplit('/',1)[-1]
    if x.get('permanent')=='Sí': continue
    link=x.get('url') or 'https://agenda.cultura.gencat.cat/'
    ev.setdefault(slug,[]).append(dict(title=re.sub(r'\s+',' ',x.get('denominaci','')).strip(),start=x['data_inici'][:10],end=x.get('data_fi',x['data_inici'])[:10],place=x.get('espai',''),url=link))
for k in ev: ev[k].sort(key=lambda e:(e['start'],e['title']))
if not d: raise SystemExit('sin datos: no toco agenda.json')
json.dump(dict(updated=today.isoformat(),events=ev),open(f'{GEN}/data/agenda.json','w'),ensure_ascii=False,indent=0)
print(len(d),'actos;',{k:len(v) for k,v in ev.items()})

# Fuente extra: agenda municipal de Cunit (WordPress, tipo «acte»)
def cunit():
    import html as H
    base='https://www.cunit.cat/wp-json/wp/v2/'
    get=lambda u: json.load(urllib.request.urlopen(urllib.request.Request(base+u,headers={'User-Agent':'PenedesSi agenda (+https://penedes.si)'}),timeout=60))
    xs=get('acte?per_page=100&orderby=date&order=desc'); out=[]; places={}
    ids=sorted({i for x in xs for i in x.get('ubicacio',[])})
    if ids:
        try: places={t['id']:H.unescape(t['name']) for t in get('ubicacio?per_page=100&include='+','.join(map(str,ids)))}
        except Exception: pass
    for x in xs:
        m=x.get('toolset-meta',{}).get('dades-esdeveniments',{})
        try: a=int(m['agenda-data-dinici']['raw']); b=int((m.get('agenda-data-fi') or {}).get('raw') or a)
        except Exception: continue
        s=datetime.datetime.fromtimestamp(a).date(); e=datetime.datetime.fromtimestamp(b).date()
        if e<today or s>lim: continue
        out.append(dict(title=re.sub(r'\s+',' ',H.unescape(re.sub('<[^>]+>','',x['title']['rendered']))).strip(),start=s.isoformat(),end=e.isoformat(),place=', '.join(places.get(i,'') for i in x.get('ubicacio',[]) if places.get(i)) or 'Cunit',url=x['link']))
    return out
try:
    c=cunit(); A=json.load(open(f'{GEN}/data/agenda.json'))
    seen={e['title'].lower() for e in A['events'].get('cunit',[])}
    A['events']['cunit']=sorted(A['events'].get('cunit',[])+[e for e in c if e['title'].lower() not in seen],key=lambda e:(e['start'],e['title']))
    json.dump(A,open(f'{GEN}/data/agenda.json','w'),ensure_ascii=False,indent=0); print('cunit.cat:',len(c),'actos')
except Exception as ex: print('cunit.cat sin datos:',ex)

# Fuentes extra municipales (no se aplican a Calafell ni Vilafranca, que tienen web propia)
import html as _H
_UA={'User-Agent':'Mozilla/5.0 (compatible; PenedesSi agenda; +https://penedes.si)'}
def _get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=_UA),timeout=60).read().decode('utf-8','ignore')
_NO=('deixalleria','bibliob','oficina de','recollida','ple ordinari','ple extraordinari','sessió plenària','punt de','horari','tancament','tallers de rebost')
def _ok(t): return not any(k in t.lower() for k in _NO)
def _clean(t): return re.sub(r'\s+',' ',_H.unescape(re.sub('<[^>]+>','',t.replace('<![CDATA[','').replace(']]>','')))).strip()
DIBA_RSS={'gelida':'https://www.gelida.cat/rss/6','sant-llorenc-d-hortons':'https://www.ajhortons.cat/rss/12','castellet-i-la-gornal':'https://www.castelletilagornal.cat/rss/12','castellvi-de-la-marca':'https://www.castellvidelamarca.cat/rss/12','el-pla-del-penedes':'https://www.elpladelpenedes.cat/rss/12','la-granada':'https://www.lagranada.cat/rss/12','les-cabanyes':'https://www.lescabanyes.cat/rss/12'}
def diba_rss(u):
    out=[]
    for pg in (1,2):
        h=_get(u+f'?page={pg}')
        for it in re.findall(r'<item>(.*?)</item>',h,re.S):
            s=re.search(r'<events:date_start>([\d-]+)',it); e=re.search(r'<events:date_end>([\d-]+)',it)
            if not s: continue
            out.append(dict(title=_clean(re.search(r'<title>(.*?)</title>',it,re.S).group(1)),start=s.group(1),end=(e or s).group(1),place=_clean((re.search(r'<ev:location>(.*?)</ev:location>',it,re.S) or re.search('()',''))[1] or ''),url=_clean(re.search(r'<link>(.*?)</link>',it,re.S).group(1))))
        if '?page=2' not in h: break
    return out
def montmell():
    out=[]; h=_get('https://www.elmontmell.cat/inici/agenda/feed/agenda.xml/30')
    for it in re.findall(r'<item>(.*?)</item>',h,re.S):
        m=re.search(r'(\d\d)/(\d\d)/(\d{4})',_H.unescape(it))
        if not m: continue
        d=f'{m[3]}-{m[2]}-{m[1]}'
        out.append(dict(title=_clean(re.search(r'<title>(.*?)</title>',it,re.S).group(1)).capitalize() if re.search(r'<title>(.*?)</title>',it,re.S).group(1).isupper() else _clean(re.search(r'<title>(.*?)</title>',it,re.S).group(1)),start=d,end=d,place='El Montmell',url=_clean(re.search(r'<link>(.*?)</link>',it,re.S).group(1))))
    return out
def diba_open(ine):
    d=json.loads(_get(f'https://do.diba.cat/api/tipus/acte/camp-rel_municipis/{ine}/ord-data_inici/desc/format/json/pag-ini/1/pag-fi/80'))
    out={}
    for ds in d.get('datasets',[]):
        if not ds['machinename'].endswith(('_ca','exposicions','actesmuseus','actesparcs','escenari')): continue
        for x in ds['elements']:
            s,e=x['data_inici'][:10],x['data_fi'][:10]
            if (datetime.date.fromisoformat(e)-datetime.date.fromisoformat(s)).days>90: continue
            out[x['acte_id']]=dict(title=_clean(x['titol']),start=s,end=e,place=_clean((x.get('grup_adreca') or {}).get('adreca_nom','')),url=x.get('acte_url') or x.get('url_general') or 'https://do.diba.cat/')
    return list(out.values())
def _merge(A,slug,xs,src):
    for x in xs:
        if x['title'].isupper(): x['title']=x['title'].capitalize()
    xs=[x for x in xs if x['end']>=today.isoformat() and x['start']<=lim.isoformat() and _ok(x['title'])]
    seen={re.sub(r'\W','',e['title'].lower()) for e in A['events'].get(slug,[])}
    new=[x for x in xs if re.sub(r'\W','',x['title'].lower()) not in seen]
    A['events'][slug]=sorted(A['events'].get(slug,[])+new,key=lambda e:(e['start'],e['title'])); print(src,slug,len(new))
A=json.load(open(f'{GEN}/data/agenda.json'))
for slug,u in DIBA_RSS.items():
    try: _merge(A,slug,diba_rss(u),'rss')
    except Exception as ex: print('rss',slug,'sin datos',ex)
try: _merge(A,'el-montmell',montmell(),'rss')
except Exception as ex: print('montmell sin datos',ex)
_T=json.load(open(f'{GEN}/data/towns.json'))
import glob as _g
_slug={json.load(open(p))['name']:os.path.basename(p)[:-5] for p in _g.glob(f'{GEN}/towns/*.json') if not p.endswith('.img.json')}
for t in _T:
    s=_slug.get(t['name'])
    if not s or s in ('calafell','vilafranca-del-penedes') or not t['idescat'].startswith('08'): continue
    try: _merge(A,s,diba_open(t['idescat'][:5]),'diba')
    except Exception as ex: print('diba',s,'sin datos',ex)
json.dump(A,open(f'{GEN}/data/agenda.json','w'),ensure_ascii=False,indent=0)
print('total',sum(len(v) for v in A['events'].values()),'actos en',len(A['events']),'municipios')

# Festivos locales oficiales (Generalitat): último año publicado, por municipio
try:
    import glob as _g2
    _ine={}
    for t in _T:
        s=_slug.get(t['name'])
        if s: _ine[t['idescat'][:5]]=s
    FL={}
    for y in (today.year+1,today.year):
        w=f"any_calendari='{y}' AND pedania='000' AND codi_municipi_ine in({','.join(repr(i) for i in _ine)})"
        d=json.loads(_get('https://analisi.transparenciacatalunya.cat/resource/b4eh-r8up.json?$limit=500&$where='+urllib.parse.quote(w)))
        if d:
            for x in d: FL.setdefault(_ine[x['codi_municipi_ine']],[]).append(x['data'][:10])
            FL={k:sorted(v) for k,v in FL.items()}; FL['_year']=y; break
    if FL: json.dump(FL,open(f'{GEN}/data/festius.json','w'),ensure_ascii=False,indent=0); print('festius',FL.get('_year'),len(FL)-1)
except Exception as ex: print('festius sin datos',ex)
