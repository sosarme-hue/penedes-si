# Descarga las fotos de un municipio desde Wikimedia Commons (1600 px) y guarda autor y licencia.
# Uso: python3 _gen/photos.py <slug>
import sys,os,json,re,time,urllib.parse,urllib.request,html
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from wk import get,UA
GEN=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(GEN)
slug=sys.argv[1]; SRC=sys.argv[2] if len(sys.argv)>2 else f'{GEN}/towns/{slug}.json'; T=json.load(open(SRC))
os.makedirs(f'{ROOT}/img/{slug}',exist_ok=True)
meta={}
want=[('hero',T['hero'])]+[(s['key'],s['img']) for s in T['sights']]
for key,f in want:
    f=f.replace('File:','')
    d=get('https://ca.wikipedia.org/w/api.php?format=json&action=query&prop=imageinfo&iiprop=url|extmetadata|size&iiurlwidth=1920&titles='+urllib.parse.quote('File:'+f))
    p=list(d['query']['pages'].values())[0]; ii=p['imageinfo'][0]; em=ii.get('extmetadata',{})
    if ii['width']<(1600 if key=='hero' else 1000): sys.exit(f'{f}: solo {ii["width"]} px, elige otra')
    if ii['width']<=1920:
        sw=1280 if ii['width']>1280 else 960
        d=get('https://ca.wikipedia.org/w/api.php?format=json&action=query&prop=imageinfo&iiprop=url&iiurlwidth=%d&titles=%s'%(sw,urllib.parse.quote('File:'+f)))
        ii['thumburl']=list(d['query']['pages'].values())[0]['imageinfo'][0]['thumburl']
    art=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',em.get('Artist',{}).get('value','')))).strip()[:80]
    meta[key]=dict(file=f,page=ii['descriptionurl'],lic=em.get('LicenseShortName',{}).get('value',''),artist=art)
    out=f'{ROOT}/img/{slug}/{key}.jpg'
    if not os.path.exists(out):
        b=None
        for i in range(5):
            try:
                b=urllib.request.urlopen(urllib.request.Request(ii['thumburl'],headers=UA),timeout=90).read(); break
            except Exception as e: print("reintento",f,e); time.sleep(30)
        if not b: sys.exit('fallo descargando '+f)
        open(out,'wb').write(b)
        os.system(f'python3 -c "from PIL import Image;im=Image.open(\'{out}\').convert(\'RGB\');im.thumbnail((1600,1600));im.save(\'{out}\',quality=82,progressive=True)"')
    time.sleep(1)
json.dump(meta,open(SRC[:-5]+'.img.json','w'),ensure_ascii=False,indent=1)
print(slug,'ok',len(meta))
