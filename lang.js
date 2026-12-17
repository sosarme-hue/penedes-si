/* Selector de idioma con tres botones visibles (ES · CA · EN). Usa el <select id="lang"> existente, que queda oculto. */
(function(){
var s=document.getElementById('lang');if(!s)return;
var st=document.createElement('style');
st.textContent='#lang{display:none!important}.lb{display:inline-flex;border:1px solid #ccd4cf;border-radius:999px;padding:3px;gap:2px;background:#fff;flex:none}.lb button{font:inherit;font-weight:700;font-size:13px;border:0;background:none;color:#173a4a;padding:6px 10px;border-radius:999px;cursor:pointer;line-height:1}.lb button[aria-pressed=true]{background:#173a4a;color:#fff}';
document.head.appendChild(st);
var w=document.createElement('div');w.className='lb';w.setAttribute('role','group');w.setAttribute('aria-label','Idioma');
['ES','CA','EN'].forEach(function(n,i){var b=document.createElement('button');b.type='button';b.textContent=n;b.lang=n.toLowerCase();
b.onclick=function(){var a=document.querySelector('link[rel=alternate][hreflang='+n.toLowerCase()+']');if(a&&self.PL!=null){try{localStorage.ml=n.toLowerCase()}catch(e){}location.href=a.getAttribute('href').replace('https://penedes.si','')+location.hash;return}s.selectedIndex=i;s.dispatchEvent(new Event('change'))};w.appendChild(b)});
s.parentNode.insertBefore(w,s);
function mark(){var i=['es','ca','en'].indexOf(document.documentElement.lang);if(i<0)i=s.selectedIndex;[].forEach.call(w.children,function(b,k){b.setAttribute('aria-pressed',k==i)})}
new MutationObserver(mark).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});mark();
})();

(function(){var s=document.createElement("script");s.src="/cc.js";document.head.appendChild(s)})();

/* Conserva el idioma al seguir enlaces internos (mapa, tarjetas, menús) */
/* Enlaces antiguos con ?lang=ca|en: llevan a la URL propia del idioma */
(function(){var m=/[?&]lang=(ca|en)\b/.exec(location.search);if(!m||self.PL==null||self.PL==['es','ca','en'].indexOf(m[1]))return;var a=document.querySelector('link[rel=alternate][hreflang='+m[1]+']');if(a)location.replace(a.getAttribute('href').replace('https://penedes.si','')+location.hash)})();
document.addEventListener('click',function(e){if(self.PL!=null)return;var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;
var i=['es','ca','en'].indexOf(document.documentElement.lang);if(i<1)return;var h=a.getAttribute('href');
if(!h||h.charAt(0)!=='/'||h.indexOf('//')===0||/[?&]lang=/.test(h)||/\.(jpg|png|svg|pdf|xml|js|css)$/i.test(h.split('#')[0]))return;
var p=h.split('#');a.setAttribute('href',p[0]+(p[0].indexOf('?')<0?'?':'&')+'lang='+['es','ca','en'][i]+(p[1]?'#'+p[1]:''))},true);

/* «Ampliar mapa»: pantalla completa del mapa de la portada, con desplazamiento en el móvil */
(function(){var m=document.querySelector('svg.mapa');if(!m)return;var h=m.parentNode;
var st=document.createElement('style');st.textContent='.mbtn{position:absolute;right:14px;top:14px;z-index:5;border:0;border-radius:999px;background:#43243b;color:#fff;font:700 14px system-ui;padding:10px 16px;box-shadow:0 2px 10px #0004;cursor:pointer}.mwrap{position:relative}.mfull{position:fixed!important;inset:0;z-index:9999;background:#f6ecd4;overflow:auto;-webkit-overflow-scrolling:touch}.mfull svg.mapa{width:auto!important;height:100vh!important;min-width:100vw;max-width:none!important;display:block}.mfull .mbtn{position:fixed}';
document.head.appendChild(st);var w=document.createElement('div');w.className='mwrap';h.insertBefore(w,m);w.appendChild(m);
var b=document.createElement('button');b.type='button';b.className='mbtn';w.appendChild(b);
var L=function(){return Math.max(0,['es','ca','en'].indexOf(document.documentElement.lang))};
var txt=function(){var f=w.classList.contains('mfull');b.textContent=f?['✕ Cerrar mapa','✕ Tancar mapa','✕ Close map'][L()]:['⤢ Ampliar mapa','⤢ Amplia el mapa','⤢ Full-screen map'][L()]};
b.onclick=function(){var f=!w.classList.contains('mfull');w.classList.toggle('mfull',f);document.body.style.overflow=f?'hidden':'';
try{if(f&&w.requestFullscreen)w.requestFullscreen().catch(function(){});else if(!f&&document.fullscreenElement)document.exitFullscreen()}catch(e){}
if(f){w.scrollLeft=(m.scrollWidth-w.clientWidth)/2}txt()};
document.addEventListener('fullscreenchange',function(){if(!document.fullscreenElement&&w.classList.contains('mfull')){w.classList.remove('mfull');document.body.style.overflow='';txt()}});
new MutationObserver(txt).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});txt()})();

(function(){var h=document.querySelector('header select#lang');if(!h||document.querySelector('a.srch'))return;var a=document.createElement('a');a.className='srch';a.href=(self.PFX||'')+'/buscar/';a.setAttribute('aria-label','Buscar');
a.innerHTML='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>';
a.style.cssText='display:inline-grid;place-items:center;width:38px;height:38px;border-radius:50%;border:1px solid #d9c9b8;color:inherit;margin-right:8px;flex:none';h.parentNode.insertBefore(a,h)})();
