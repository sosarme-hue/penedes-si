# Página /anade-tu-negocio/: alta gratuita de un negocio. Prepara un correo a info@guias.ai (sin scripts en el servidor).
import os, json, html
E = html.escape
GEN = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(GEN)
CSS = open(f'{GEN}/town.css').read() + open(f'{GEN}/dir.css').read()
import sys; sys.path.insert(0, GEN)
from dirpages import SCRIPT, tr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from footer import FO, FC
towns = sorted(json.load(open(f'{GEN}/data/towns.json')), key=lambda x: x['name'])
G = '<a class="gai" href="https://guias.ai/?origen=penedes.si" data-t="Guias.ai · Para empresas|Guias.ai · Per a empreses|Guias.ai · For businesses"></a>'
opts = ''.join(f'<option>{E(t["name"])}</option>' for t in towns)
def f(name, es, ca, en, kind='text', req=True):
    return f'<label><span data-t="{tr(es,ca,en)}"></span><input type="{kind}" name="{name}"{" required" if req else ""}></label>'
body = f'''<section class="wrap fic alta">
<nav class="crumbs"><a href="/">Penedès</a> / <span data-t="{tr('Añade tu negocio','Afegeix el teu negoci','List your business')}"></span></nav>
<div class="tag">Penedès Sí × Guias.ai</div>
<h1 data-t="{tr('Añade tu negocio a Penedès Sí','Afegeix el teu negoci a Penedès Sí','List your business on Penedès Sí')}"></h1>
<p class="lead" data-t="{tr('Gratis y en tres idiomas. La ficha básica incluye nombre, dirección, teléfono, web, categoría y mapa. Revisamos cada ficha antes de publicarla.','Gratis i en tres idiomes. La fitxa bàsica inclou nom, adreça, telèfon, web, categoria i mapa. Revisem cada fitxa abans de publicar-la.','Free and in three languages. The basic listing includes name, address, phone, website, category and map. We review every listing before publishing it.')}"></p>
<p data-t="{tr('Si tu negocio ya aparece en la guía y algún dato no es correcto, usa también este formulario para pedir el cambio.','Si el teu negoci ja surt a la guia i alguna dada no és correcta, fes servir també aquest formulari per demanar el canvi.','If your business is already listed and something is wrong, use this form to ask for a correction too.')}"></p>
<p id="baja-info" data-t="{tr('Si tu negocio aparece en la guía y prefieres no estar, tienes derecho a pedir la baja de la ficha: elige «Pedir la baja de mi ficha» y cuéntanos que eres el titular. La borramos en un plazo máximo de 30 días.','Si el teu negoci surt a la guia i prefereixes no ser-hi, tens dret a demanar la baixa de la fitxa: tria «Demanar la baixa de la meva fitxa» i explica’ns que n’ets el titular. L’esborrem en un termini màxim de 30 dies.','If your business is listed and you’d rather not be, you have the right to ask for the listing to be removed: choose «Remove my listing» and tell us you are the owner. We delete it within 30 days at most.')}"></p>
<form id="alta">
<label><span data-t="{tr('Qué quieres hacer','Què vols fer','What do you want to do')}"></span><select name="tipo"><option data-t="{tr('Dar de alta mi negocio','Donar d’alta el meu negoci','Add my business')}"></option><option data-t="{tr('Corregir los datos de mi negocio','Corregir les dades del meu negoci','Correct my business details')}"></option><option value="baja" data-t="{tr('Pedir la baja de mi ficha','Demanar la baixa de la meva fitxa','Remove my listing')}"></option></select></label>
<label><span data-t="{tr('Municipio','Municipi','Town')}"></span><select name="municipio" required>{opts}</select></label>
{f('negocio','Nombre del negocio','Nom del negoci','Business name')}
{f('categoria','Tipo de negocio','Tipus de negoci','Type of business')}
{f('direccion','Dirección','Adreça','Address')}
{f('telefono','Teléfono','Telèfon','Phone','tel',False)}
{f('web','Web o redes sociales','Web o xarxes socials','Website or social media','text',False)}
<label><span data-t="{tr('Descripción y horario','Descripció i horari','Description and opening hours')}"></span><textarea name="mensaje" rows="5"></textarea></label>
<label class="chk"><input type="checkbox" required> <span data-t="{tr('Soy el responsable del negocio o tengo permiso para darlo de alta.','Soc el responsable del negoci o tinc permís per donar-lo d’alta.','I run this business or have permission to list it.')}"></span></label>
<button type="submit" class="pill" data-t="{tr('Preparar el correo →','Preparar el correu →','Prepare the email →')}"></button>
<p class="note" data-t="{tr('Al pulsar se abre tu programa de correo con la solicitud ya escrita, dirigida a info@guias.ai. Solo tienes que enviarla. No incluyas contraseñas ni datos bancarios.','En prémer s’obre el teu programa de correu amb la sol·licitud ja escrita, adreçada a info@guias.ai. Només l’has d’enviar. No hi incloguis contrasenyes ni dades bancàries.','Pressing the button opens your email app with the request already written to info@guias.ai. You just need to send it. Do not include passwords or bank details.')}"></p>
</form>
<div class="more"><h2 data-t="{tr('¿Quieres algo más que la ficha?','Vols alguna cosa més que la fitxa?','Want more than a listing?')}"></h2>
<p data-t="{tr('Guias.ai prepara webs en tres idiomas, publicidad local y SEO para negocios del Penedès.','Guias.ai prepara webs en tres idiomes, publicitat local i SEO per a negocis del Penedès.','Guias.ai builds three-language websites, local advertising and SEO for Penedès businesses.')}"></p>
<a class="gai" href="https://guias.ai/?origen=penedes.si" data-t="{tr('Ver servicios en Guias.ai →','Veure serveis a Guias.ai →','See services on Guias.ai →')}"></a></div>
</section>'''
css = '.alta form{display:grid;gap:14px;max-width:640px;margin:22px 0}.alta label{display:grid;gap:6px;font-weight:600}.alta input,.alta select,.alta textarea{font:inherit;padding:.6em .7em;border:1px solid #d6cfc4;border-radius:10px;background:#fff}.alta .chk{display:flex;gap:8px;font-weight:400;align-items:flex-start}.alta .note{font-size:14px;color:#666}.alta button{justify-self:start;cursor:pointer;border:0}.alta .more{margin:34px 0;padding:22px;border-radius:16px;background:#0b1020;color:#e6e8ef;max-width:640px}.alta .more h2{color:#fff;margin:0 0 8px}'
js = '''<script>
(()=>{const m=new URLSearchParams(location.search).get('m');if(!m)return;const sl=t=>t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');const o=[...document.querySelectorAll('select[name=municipio] option')].find(x=>sl(x.textContent)===m);if(o)o.selected=true})();
(()=>{const fm=document.getElementById('alta'),sel=fm.tipo,req=[fm.categoria,fm.direccion],tx=fm.mensaje,q=new URLSearchParams(location.search),
ph=['Si pides la baja, cuéntanos que eres el titular. Borramos la ficha en un plazo máximo de 30 días.','Si demanes la baixa, explica’ns que n’ets el titular. Esborrem la fitxa en un termini màxim de 30 dies.','If you’re asking for removal, tell us you’re the owner. We delete the listing within 30 days at most.'];
const upd=()=>{const b=sel.value==='baja';req.forEach(x=>x.required=!b);tx.placeholder=b?ph[Math.max(0,['es','ca','en'].indexOf(document.documentElement.lang))]:''};
sel.onchange=upd;const ol=self.onlang;self.onlang=()=>{if(ol)ol();upd()};
if(q.get('baja')){sel.value='baja';if(q.get('n'))fm.negocio.value=q.get('n');if(q.get('u'))tx.value=q.get('u')+'\\n\\n';document.getElementById('baja-info').scrollIntoView()}upd()})();
document.getElementById('alta').onsubmit=e=>{e.preventDefault();const F=new FormData(e.target),k=['tipo','municipio','negocio','categoria','direccion','telefono','web','mensaje'],
lab=['Solicitud','Municipio','Negocio','Tipo','Dirección','Teléfono','Web','Descripción y horario'],sel=e.target.tipo;
const v=k.map((x,i)=>lab[i]+': '+(x=='tipo'?sel.options[sel.selectedIndex].text:(F.get(x)||'')));
location.href='mailto:info@guias.ai?subject='+encodeURIComponent((sel.value==='baja'?'BAJA · ':'')+'Penedès Sí · '+F.get('municipio')+' · '+F.get('negocio'))+'&body='+encodeURIComponent(v.join('\\n')+'\\n\\nOrigen: penedes.si')}
</script>'''
page = f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Añade tu negocio · Penedès Sí</title><meta name="description" content="Da de alta gratis tu negocio del Penedès en Penedès Sí, en castellano, catalán e inglés."><link rel="canonical" href="https://penedes.si/anade-tu-negocio/">
<style>{CSS}{css}</style>
<header class="wrap"><a class="brand" href="/">Penedès <b>Sí</b></a><nav><a href="/#towns" data-t="Municipios|Municipis|Towns"></a>{G}</nav><select id="lang" aria-label="Idioma"><option>ES</option><option>CA</option><option>EN</option></select></header>
<main>{body}</main>
{FO}<small>Penedès Sí × Guias.ai</small>{FC}
{SCRIPT}{js}<script src="/lang.js"></script></html>'''
os.makedirs(f'{ROOT}/anade-tu-negocio', exist_ok=True)
open(f'{ROOT}/anade-tu-negocio/index.html', 'w').write(page)
print('ok alta')
