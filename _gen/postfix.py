# Correcciones lingüísticas de los textos generados (contracciones «del/al», «an» en inglés, gentilicios en mayúscula).
# Se aplica a todo el HTML de la web al final de build.py y categorias.py. Uso manual: python3 _gen/postfix.py
import os, re, glob, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAT = ('argentinian argentine italian japanese mexican catalan catalonian spanish mediterranean chinese indian thai french greek peruvian basque galician '
       'american asian turkish lebanese brazilian venezuelan colombian moroccan korean vietnamese portuguese german british english irish uruguayan '
       'cuban andalusian asturian nepalese pakistani syrian persian middle-eastern european latin').split()
NATRE = re.compile(r'\b(' + '|'.join(NAT) + r')\b')
def fix_rom(s):  # castellano y catalán
    s = re.sub(r'\b([Dd])e [Ee]l (?=[A-ZÀ-Ýa-zà-ý])', lambda m: m.group(1) + 'el ', s)
    s = re.sub(r'(?<![\w’\'])([Aa]) [Ee]l (?=[A-ZÀ-Ý])', lambda m: m.group(1) + 'l ', s)
    return s
def fix_en(s):
    s = NATRE.sub(lambda m: m.group(1)[0].upper() + m.group(1)[1:], s)
    s = re.sub(r'\b([Aa]) (?=(?:[AEIOaei]|[Oo](?!ne\b)|[Uu](?!ni|se|s[ue]|ro|k\b)))', lambda m: m.group(1) + 'n ', s)
    s = re.sub(r'\b([Aa])n (?=(?:Uni|uni|Euro|euro|one\b|use|usu))', lambda m: m.group(1) + ' ', s)
    return s
def fix_dt(m):
    v = html.unescape(m.group(2)); p = v.split('|')
    if len(p) == 3:
        p = [fix_rom(p[0]), fix_rom(p[1]), fix_en(p[2])]
    else:
        p = [fix_rom(x) for x in p]
    return f'{m.group(1)}="{html.escape("|".join(p), quote=True)}"'
def fix_html(s):
    s = re.sub(r'(data-t)="([^"]*)"', fix_dt, s)
    s = re.sub(r'(<title>)(.*?)(</title>)', lambda m: m.group(1) + fix_rom(m.group(2)) + m.group(3), s, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")([^"]*)', lambda m: m.group(1) + fix_rom(m.group(2)), s)
    s = re.sub(r'(<h1[^>]*>)([^<]*)', lambda m: m.group(1) + fix_rom(m.group(2)), s)
    return s
def run(paths=None):
    n = 0
    for f in paths or glob.glob(f'{ROOT}/**/*.html', recursive=True):
        if '/_gen/' in f: continue
        s = open(f, encoding='utf-8').read(); t = fix_html(s)
        if t != s: open(f, 'w', encoding='utf-8').write(t); n += 1
    print('postfix', n)
if __name__ == '__main__': run()
