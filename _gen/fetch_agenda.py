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
