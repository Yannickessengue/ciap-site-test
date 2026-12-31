"""Version anglaise des pages principales (en/…), produite à partir des pages françaises construites.
python3 tools/anglais.py   (à lancer après tools/integrer.py ; integrer.py l'appelle lui-même)
Les textes absents de src/en/traductions.py restent en français (textes signés, pages non traduites)."""
import re, sys, pathlib, html
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'src/en'))
import importlib, traductions
importlib.reload(traductions)
SITE = 'https://ciapphilo.org'
EXTRA = {}
OGT = {}     # og:title imposé (fiches du répertoire)   # pages dont integrer.py fournit lui-même le contenu anglais : nom -> {main, _title, _desc}
def en_pages(): return list(traductions.PAGES) + [n for n in EXTRA if n not in traductions.PAGES]
EN = en_pages()

def url(name, en):
    base = SITE + '/' + ('en/' if en else '')
    return base + ('' if name == 'index.html' else name)

def alternates(name):
    return (f'<link rel="alternate" hreflang="fr" href="{url(name, False)}">\n<link rel="alternate" hreflang="en" href="{url(name, True)}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{url(name, False)}">\n')

# Nom officiel en anglais (statuts) : Inter-African Council for Philosophy, en abrégé IACP.
def iacp(t):
    # texte uniquement anglais : IACP seul (sauf le nom propre « Nouvelles du CIAP »)
    t = t.replace('CIAP/IACP', 'IACP')
    return re.sub(r'(?<!du )(?<!du <i>)\bCIAP\b', 'IACP', t)
HABILLAGE = [
 ('<span class="tb-l">Conseil Inter-Africain de Philosophie (CIAP) · <span lang="en">Inter-African Council for Philosophy (IACP)</span><span class="tb-f"> · cofondé en 1973 par Paulin J. Hountondji</span></span>',
  '<span class="tb-l">Inter-African Council for Philosophy (IACP) · <span lang="fr">Conseil Inter-Africain de Philosophie (CIAP)</span><span class="tb-f"> · co-founded in 1973 by Paulin J. Hountondji</span></span>'),
 ('<p>Conseil Inter-Africain de Philosophie (CIAP)<br><span lang="en">Inter-African Council for Philosophy (IACP)</span><br>',
  '<p>Inter-African Council for Philosophy (IACP)<br><span lang="fr">Conseil Inter-Africain de Philosophie (CIAP)</span><br>'),
 ('© 2026 Conseil Inter-Africain de Philosophie (CIAP) · <span lang="en">Inter-African Council for Philosophy (IACP)</span> ·',
  '© 2026 Inter-African Council for Philosophy (IACP) · <span lang="fr">Conseil Inter-Africain de Philosophie (CIAP)</span> ·'),
]
TITRE_ACCUEIL = 'IACP — Inter-African Council for Philosophy'

def traduire(name):
    fr = (R / name).read_text(encoding='utf-8')
    global EN
    EN = en_pages()
    x = EXTRA.get(name, {})
    d = {**traductions.COMMUN, **traductions.PAGES.get(name, {}), **{k: v for k, v in x.items() if k.startswith('_')}}
    if 'main' in x:
        fr_src = fr
        fr = re.sub(r'<main id="top">.*</main>', lambda m: '<main id="top">\n' + x['main'] + '\n</main>', fr, count=1, flags=re.S)
    else: fr_src = fr
    # le message du président (1er janvier 2027) n'existe qu'en français sur l'accueil : pas de bloc dans la version anglaise
    fr = re.sub(r'<section class="pres" id="message-du-president".*?</section>\n', '', fr, count=1, flags=re.S)
    def rep_text(m):
        a, t, b = m.group(1), m.group(2), m.group(3)
        k = t.strip()
        if k in d:
            lead = t[:len(t) - len(t.lstrip())]; trail = t[len(t.rstrip()):]
            return a + lead + iacp(d[k]) + trail + b
        return m.group(0)
    head, body = fr.split('</head>', 1)
    for a_, b_ in HABILLAGE: body = body.replace(a_, b_)
    # textes entre balises, hors scripts et svg
    def hors_scripts(t, f):
        ps = re.split(r'(<script.*?</script>|<style.*?</style>)', t, flags=re.S)
        return ''.join(f(p) if i % 2 == 0 else p for i, p in enumerate(ps))
    def tr(t):
        t = re.sub(r'(>)([^<>]+)(<)', rep_text, t)
        return re.sub(r'((?:alt|aria-label|title|placeholder|value)=")([^"]+)(")', rep_text, t)
    if 'main' in x:
        # contenu anglais déjà écrit : on ne traduit que l'habillage (les titres originaux restent intacts)
        pre, rest = body.split('<main id="top">', 1); m, post = rest.split('</main>', 1)
        m = hors_scripts(m, lambda t: re.sub(r'(>)([^<>]+)(<)', lambda z: z.group(1) + iacp(z.group(2)) + z.group(3), t))
        body = hors_scripts(pre, tr) + '<main id="top">' + m + '</main>' + hors_scripts(post, tr)
    else:
        body = hors_scripts(body, tr)
    body = body.replace('<sup>e</sup>', '<sup>th</sup>').replace('<sup>er</sup>', '<sup>st</sup>')
    # liens : vers les pages anglaises quand elles existent, ancres internes de la page
    def rep_href(m):
        h = m.group(1)
        if h.startswith('#'): return f'href="en/{name}{h}"'
        p = h.split('#')[0]
        if p in EN: return f'href="en/{h}"'
        return m.group(0)
    body = re.sub(r'href="([^":]+?)"', rep_href, body)
    body = body.replace('<option value="en">', '<option value="en" selected>', 1)
    t, dsc = (TITRE_ACCUEIL if name == 'index.html' else iacp(d['_title'])), iacp(d['_desc'])
    head = re.sub(r'\n?<base href="[^"]*">', '', head)
    head = head.replace('<html lang="fr">', '<html lang="en">').replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="' + '../' * (name.count('/') + 1) + '">', 1)
    head = re.sub(r'<title>.*?</title>', f'<title>{html.escape(t)}</title>', head, flags=re.S)
    head = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{html.escape(dsc)}">', head)
    head = re.sub(r'<meta property="og:title" content=".*?">', f'<meta property="og:title" content="{html.escape(OGT.get(name, t))}">', head)
    head = re.sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{html.escape(dsc)}">', head)
    head = head.replace('content="fr_FR"', 'content="en_GB"')
    head = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url(name, True)}">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url(name, True)}">\n' + alternates(name), head)
    fr_head = re.sub(r'(<link rel="canonical" href="[^"]*">)', lambda m: m.group(1) + '\n' + alternates(name), fr_src.split('</head>', 1)[0], count=1)
    (R / name).write_text(fr_head + '</head>' + fr_src.split('</head>', 1)[1], encoding='utf-8')
    out = R / 'en' / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head + '</head>' + body, encoding='utf-8')
    # textes restés en français (contrôle)
    reste = [x.strip() for x in re.findall(r'>([^<>]+)<', re.sub(r'<script.*?</script>|<style.*?</style>', '', body.split('<main', 1)[1].split('</main>')[0], flags=re.S))
             if re.search(r'[a-zà-ÿ]{3}', x) and x.strip() not in d.values()] if 'main' not in x else []
    return 'en/' + name, reste

if __name__ == '__main__':
    for n in EN:
        p, reste = traduire(n)
        print(p, 'textes non traduits :', len(reste))
        for x in reste[:60]: print('   ·', x[:110])
