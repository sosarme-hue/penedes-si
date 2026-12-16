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
