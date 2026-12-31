"""Intégration des nouvelles fonctionnalités (PR 01) dans le site en ligne, en gardant son style.

python3 tools/integrer.py
Part des pages d'origine (src/origine/*.html, copie du site en ligne) et écrit les pages à la racine :
- menu avec sous-menus, carte du pied de page allégée, référencement (canonique, aperçus, Schema.org) ;
- accueil : défilement de deux grandes images, bandeau African Philosophy Diffusion, prochains événements, Observatoire ;
- nouvelles pages : agenda (+ fiches d'événement), diffusion, observatoire, espace-hountondji ;
- sitemap.xml, robots.txt.
"""
import json, re, html, pathlib, datetime, sys
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'tools'))
from commun import esc, ital, fdate, fperiode, STATUT, TYPES, sort_ev
import publications, repertoire

SITE = 'https://ciapphilo.org'
MAIL = 'contact@ciapphilo.org'
TODAY = datetime.date.today().isoformat()
ORIG = R / 'src/origine'
SILH = (R / 'assets/afrique-silhouette.svg').read_text(encoding='utf-8')
EVTS = [x for x in json.loads((R / 'data/evenements.json').read_text(encoding='utf-8'))['evenements'] if x['statut_publication'] == 'publie']
INST = [x for x in json.loads((R / 'data/institutions.json').read_text(encoding='utf-8'))['institutions'] if x['statut_publication'] == 'publie']
LOCK = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>'
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

# ------------------------------------------------------------------ menu
MENU = [
 ('Le CIAP', 'le-ciap.html', ([('Mot du président', 'president.html')] if __import__('os').environ.get('CIAP_PREPROD') == '1' else []) + [('Histoire &amp; gouvernance', 'le-ciap.html'), ('Statuts', 'statuts.html'), ('Documents', 'documents.html'), ('Partenaires', 'partenaires.html')]),
 ('Agenda &amp; diffusion', 'agenda.html', [('Agenda scientifique', 'agenda.html'), ('African Philosophy Diffusion', 'diffusion.html'), ('<i>Nouvelles du CIAP</i>', 'diffusion.html#nouvelles'), ('Actualités', 'actualites.html'), ('Médias', 'medias.html')]),
 ('Observatoire', 'observatoire.html', [('Carte et répertoire', 'observatoire.html'), ('Répertoire des sites', 'repertoire-sites.html'), ('Annuaire des sociétés', 'societes.html'), ('Enregistrer sa société', 'societes.html#enregistrer')]),
 ('Tokyo 2028', 'tokyo-2028.html', [('Cap sur Tokyo 2028', 'tokyo-2028.html'), ('Congrès &amp; rencontres', 'congres.html'), ('Biennale de philosophie (BIPSEFA)', 'biennale.html'), ('Éthiopie 2032', 'congres.html#ethiopie-2032')]),
 ('Publications', 'publications.html', [('Revue <i>Conséquence</i>', 'revue.html'), ('Publications &amp; recherches', 'publications.html'), ('Manuel interafricain', 'manuel-interafricain.html'), ('Proposer un projet de recherche', 'publications.html#projets'), ('Enseignement', 'enseignement.html')]),
 ('Mémoire &amp; archives', 'memoire.html', [('Espace Mémoire', 'memoire.html'), ('Espace Hountondji', 'espace-hountondji.html'), ('Hommage à Tanella Boni', 'tanella-boni.html'), ('Archives historiques', 'memoire.html#archives'), ('Cotonou 2025 en images', 'medias.html#gal')]),
]
def section_of(name):
    for i, (_, h, subs) in enumerate(MENU):
        if name == 'index.html': return None
        if name == h or any(name == x.split('#')[0] for _, x in subs): return i
    return None

def menu(name):
    cur = section_of(name)
    li = []
    for i, (lab, href, subs) in enumerate(MENU):
        on = ' class="on"' if i == cur else ''
        sub = ''.join(f'<li><a href="{h}">{l}</a></li>' for l, h in subs)
        li.append(f'      <li class="dd"><a href="{href}"{on}>{lab}</a><ul class="sub">{sub}</ul></li>')
    li.append(f'      <li><a class="mbr{" on" if name == "espace-membres.html" else ""}" href="espace-membres.html">{LOCK}<span>Espace membres</span></a></li>')
    li.append(f'      <li><a class="cta{" on" if name == "adherer.html" else ""}" href="adherer.html">Adhérer</a></li>')
    return '<ul class="menu" id="menu">\n' + '\n'.join(li) + '\n    </ul>'

# ------------------------------------------------------------------ en-tête : référencement
ORG = {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "/#ciap", "name": "Conseil Inter-Africain de Philosophie",
       "alternateName": ["CIAP", "Inter-African Council for Philosophy", "IACP"], "url": SITE + "/", "logo": SITE + "/assets/logo-color.png",
       "foundingDate": "1973-01-03", "foundingLocation": {"@type": "Place", "name": "Cotonou, Bénin"}, "email": MAIL,
       "sameAs": ["https://www.facebook.com/profile.php?id=61586312145628"]}

def seo(name, title, desc, ld=None, noindex=False):
    url = SITE + '/' + ('' if name == 'index.html' else name)
    lds = ([ORG] if name == 'index.html' else []) + (ld if isinstance(ld, list) else [ld] if ld else [])
    if name != 'index.html':
        lds.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": html.unescape(re.sub(r'<[^>]+>', '', title.split(' — ')[0])), "item": url}]})
    return (f'<link rel="canonical" href="{url}">\n' + ('<meta name="robots" content="noindex, nofollow">\n' if noindex else '') +
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="CIAP/IACP — Conseil Inter-Africain de Philosophie · Inter-African Council for Philosophy">\n'
            f'<meta property="og:title" content="{esc(repertoire.OG_TITLE.get(name, title))}"><meta property="og:description" content="{esc(desc)}">\n'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/{repertoire.OG_IMG.get(name, "assets/og-ciap.jpg")}"><meta property="og:locale" content="fr_FR">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            + ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in lds) +
            '<link rel="stylesheet" href="assets/ciap-plus.css">\n')

NOM_FR, NOM_EN = 'Conseil Inter-Africain de Philosophie', 'Inter-African Council for Philosophy'
def titre_bilingue(t, name):
    t = t.replace('Sociétés membres', 'Annuaire des sociétés de philosophie')
    if name == 'index.html': return f'CIAP/IACP — {NOM_FR} | {NOM_EN}'
    if 'IACP' in t: return t
    t = re.sub(r'\s+[—|·-]\s+(?:Agenda du )?CIAP$', '', t)
    if re.search(r'\bCIAP\b', t): return re.sub(r'\bCIAP\b', 'CIAP/IACP', t, count=1)
    return t + ' — CIAP/IACP'

CORRECTIONS = [  # consigne du 28 décembre 2026
 ('<a href="societes.html">Sociétés membres</a>', '<a href="societes.html">Annuaire des sociétés</a>'),
 ('<a href="societes.html" class="on">Sociétés membres</a>', '<a href="societes.html" class="on">Annuaire des sociétés</a>'),
 ('<a class="btn white" href="societes.html">Sociétés membres', '<a class="btn white" href="societes.html">Annuaire des sociétés'),
 ('<h1>Sociétés <em>membres</em></h1>', '<h1>Annuaire des <em>sociétés de philosophie</em></h1>'),
 ('<a href="index.html">Accueil</a> · Sociétés membres</div>', '<a href="index.html">Accueil</a> · Annuaire des sociétés</div>'),
 ('<p>Il publie les statuts et les orientations philosophiques du Conseil. Faute de moyens, la revue entre ensuite en sommeil.</p>',
  '<p>Il publie le préambule des statuts et les orientations philosophiques du Conseil. Faute de moyens, la revue entre ensuite en sommeil.</p>'),
 ('Les statuts du CIAP et leur préambule ont été publiés dans le premier numéro de <i>Conséquence</i> (1974), puis dans le <i>Bulletin d’information du CIAP</i> n°2 (Cotonou, 1981). Le texte intégral n’est plus disponible aujourd’hui : sa recherche se poursuit.',
  'Le préambule des statuts du CIAP a été publié dans le premier numéro de <i>Conséquence</i> (1974), et non leur texte intégral. Le <i>Bulletin d’information du CIAP</i> n°2 (Cotonou, 1981) reste une piste à vérifier. Le texte intégral des statuts n’est pas disponible aujourd’hui : sa recherche se poursuit.'),
 ('<p>Le numéro fondateur, avec les statuts du CIAP : numérisation en cours.</p>', '<p>Le numéro fondateur, avec le préambule des statuts du CIAP : numérisation en cours.</p>'),
 ('<div class="cg red"><div class="w">Publication annoncée</div>', '<div class="cg red"><div class="w">Paru en 2025</div>'),
 ('Danièle Dona-Fologo et Abel Kouvouama. Un ouvrage dédié à Paulin J. Hountondji.</p></div>',
  'Danièle Dona-Fologo et Abel Kouvouama. Un ouvrage dédié à Paulin J. Hountondji.</p><p style="margin-top:12px"><a class="lk" href="manuel-interafricain.html">Fiche et plaquette PDF →</a></p></div>'),
]

def finir(s, name, title=None, desc=None, ld=None, noindex=False):
    for a_, b_ in CORRECTIONS: s = s.replace(a_, b_)
    s = s.replace('<li><a href="societes.html">Annuaire des sociétés</a></li>', '<li><a href="societes.html">Annuaire des sociétés</a></li><li><a href="repertoire-sites.html">Répertoire des sites</a></li>')
    s = s.replace('<div class="callout"><div><h3>Votre société n’apparaît pas', '<div class="propose"><div><h3>Les sites de la philosophie en Afrique</h3><p>Départements, sociétés, centres de recherche, collectifs et réseaux : leurs sites web sont réunis, pays par pays, dans le répertoire numérique du CIAP.</p></div><a class="btn line" href="repertoire-sites.html">Répertoire des sites</a></div>\n    <div class="callout"><div><h3>Votre société n’apparaît pas', 1)
    title = titre_bilingue(html.unescape(title or re.search(r'<title>(.*?)</title>', s).group(1)), name)
    t = title
    d = desc or (re.search(r'<meta name="description" content="(.*?)">', s) or [None, ''])[1]
    if title: s = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', s)
    if desc: s = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{esc(desc)}">', s)
    s = s.replace('<link rel="stylesheet" href="assets/style.css">', '<link rel="stylesheet" href="assets/style.css">\n' + seo(name, html.unescape(t), html.unescape(d), ld, noindex))
    s = re.sub(r'<ul class="menu" id="menu">.*?</ul>', lambda m: menu(name), s, count=1, flags=re.S)
    s = re.sub(r'<svg class="afmap foot".*?</svg>', '<img class="afmap foot" src="assets/carte-pied.svg" alt="Carte de l’Afrique : le réseau du CIAP" width="600" height="640" loading="lazy">', s, flags=re.S)
    s = re.sub(r'(Suivre le CIAP sur Facebook</a>)(</div></div>)', lambda m: m.group(1) + f'<a class="fmbr" href="espace-membres.html">{LOCK}<span>Espace membres</span></a>' + m.group(2), s, count=1)
    s = s.replace('<span><a href="mentions-legales.html">Mentions légales</a>', '<span><a href="espace-membres.html">Espace membres</a> · <a href="mentions-legales.html">Mentions légales</a>', 1)
    # bannières intérieures (consigne du 28 déc.) : plus de carte décorative ; fil d'Ariane hors de la bannière
    m_ = re.search(r'(<section class="phero[^"]*">.*?)\s*<div class="crumbs">(.*?)</div>(\s*</div>\s*</section>)', s, re.S)
    if m_ and 'crumbs-bar' not in s:
        s = s[:m_.start()] + f'<div class="crumbs-bar"><div class="wrap crumbs">{m_.group(2)}</div></div>\n' + m_.group(1) + m_.group(3) + s[m_.end():]
    s = s.replace('<span class="tb-l">Conseil Inter-Africain de Philosophie — cofondé en 1973 par Paulin J. Hountondji</span>', '<span class="tb-l">Conseil Inter-Africain de Philosophie (CIAP) · <span lang="en">Inter-African Council for Philosophy (IACP)</span><span class="tb-f"> · cofondé en 1973 par Paulin J. Hountondji</span></span>', 1)
    s = s.replace('<p>Conseil Inter-Africain de Philosophie<br>Inter-African Council for Philosophy<br>', '<p>Conseil Inter-Africain de Philosophie (CIAP)<br><span lang="en">Inter-African Council for Philosophy (IACP)</span><br>', 1)
    s = s.replace('© 2026 Conseil Inter-Africain de Philosophie ·', '© 2026 Conseil Inter-Africain de Philosophie (CIAP) · <span lang="en">Inter-African Council for Philosophy (IACP)</span> ·', 1)
    s = s.replace('<script src="assets/site.js"></script>', '<script src="assets/site.js"></script>\n<script src="assets/ciap-plus.js"></script>')
    s = s.replace('<a href="espace-membres.html">Espace membres</a>', '<a class="tb-x" href="agenda.html">Agenda</a><a class="tb-x" href="diffusion.html">S’abonner aux annonces</a><a href="espace-membres.html">Espace membres</a>', 1)
    (R / name).parent.mkdir(parents=True, exist_ok=True)
    (R / name).write_text(s, encoding='utf-8')
    PAGES.append(name)

PAGES = []
TEMPLATE = (ORIG / 'statuts.html').read_text(encoding='utf-8')

def nouvelle(name, title, desc, main, ld=None, depth=0, noindex=False):
    s = re.sub(r'<main id="top">.*</main>', lambda m: f'<main id="top">\n{main}\n</main>', TEMPLATE, count=1, flags=re.S)
    s = re.sub(r'<a href="[^"]+" class="on">', '<a href="#">', s)
    if depth: s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../">', 1)
    finir(s, name, title, desc, ld, noindex)

def phero(eyebrow, h1, lead, crumb):
    return (f'<div class="crumbs-bar"><div class="wrap crumbs"><a href="index.html">Accueil</a> · {crumb}</div></div>\n'
            f'<section class="phero">\n  <div class="wrap">\n    <div class="eyebrow">{eyebrow}</div>\n    <h1>{h1}</h1>\n'
            f'    <p class="lead">{lead}</p>\n  </div>\n</section>')

# ------------------------------------------------------------------ éléments réutilisés
def ev_row(e):
    lieu = ', '.join(x for x in [e.get('lieu'), e.get('pays')] if x)
    st = STATUT.get(e['statut_evenement'], ('', ''))[0]
    return (f'<li data-t="{e["type"]}"><a href="evenements/{e["id"]}.html"><span class="ev-d">{esc(fperiode(e))}</span>'
            f'<span class="ev-t"><b>{ital(esc(e["titre"]))}</b><small>{esc(lieu)} · {esc(TYPES.get(e["type"], ""))}</small></span>'
            f'<span class="ev-s s-{e["statut_evenement"]}">{st}</span></a></li>')

# La liste African Philosophy Diffusion est gérée hors du site : le site ne fait qu'y renvoyer.
NOUVELLES_PRETES = True   # formulaire Infomaniak branché le 28 déc. 2026
LISTE_URL = 'https://groups.google.com/g/african-philosophy-diffusion'
LISTE_PRETE = True   # groupe Google créé, modéré et testé (28 déc. 2026)
LISTE_BTN = (f'<a class="btn red" href="{LISTE_URL}" target="_blank" rel="noopener">S’abonner à la liste ' + ARROW + '</a>'
             '<a class="btn dark" href="mailto:african-philosophy-diffusion+subscribe@googlegroups.com">S’abonner par e-mail</a>')

# Formulaire Nouvelles du CIAP : code d'intégration de l'outil Newsletter d'Infomaniak (formulaire n° 28294),
# repris tel quel pour les champs, la clé, l'anti-robot (ALTCHA) et les scripts ; seule l'apparence suit le site.
# Si le formulaire est modifié dans le Manager Infomaniak, recopier ici la nouvelle valeur de "key".
INF_KEY = 'eyJpdiI6IkdZTUZNRDV2SHYzdXMrWmd0MURFa3ZkVnBaMlg3WU83S3RaUVloaktvbzA9IiwibWFjIjoiZGE2ODg3YWNmOWIwNjVlNDc5YTkwMTgxOTVkZTZhNzg5MjNiZjM0MWZlMWUwNDQ4YWZlOGY3MzA1ZDA1NmI4OSIsInZhbHVlIjoiaGpsZjk1SHJhczdzaTVTOXZZMzZOaEVVVnFVUGx6dmlKeGlJNE1UV01kQT0ifQ=='
INF_V = '1798459200'
def nouv_form(id, en=False):
    L = (lambda f, n: n) if en else (lambda f, n: f)
    return f'''<form method="post" action="https://newsletter.infomaniak.com/v3/api/1/newsletters/webforms/28294/submit" class="inf-form nouv-f"><input type="text" name="inf_email_check" autocomplete="off" tabindex="-1" aria-hidden="true" style="display:none"><input type="text" name="website" autocomplete="off" tabindex="-1" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden;"><input type="hidden" name="key" value="{INF_KEY}"><input type="hidden" name="webform_id" value="28294">
<div class="inf-main_caeb849de01d6c60e5eefb19f3719471">
  <div class="inf-success" style="display:none"><p class="nouv-ok">{L("Vérifiez votre messagerie pour confirmer votre inscription.", "Check your inbox to confirm your subscription.")}</p><p><a href="#" class="inf-btn lk">{L("← Retour", "← Back")}</a></p></div>
  <div class="inf-content">
    <div class="inf-input inf-input-text"><label for="{id}">{L("Adresse électronique", "Email address")} *</label><input id="{id}" type="email" name="inf[1]" data-inf-meta="1" data-inf-error="" required="required" autocomplete="email" placeholder="{L("votre@courriel", "your@email")}"></div>
    <script src="https://newsletter.infomaniak.com/v3/static/mcaptcha/altcha.min.js?v={INF_V}" type="module"></script>
    <altcha-widget hidelogo hidefooter floating challengeurl="https://newsletter.infomaniak.com/v3/altcha-challenge"></altcha-widget>
    <script src="https://newsletter.infomaniak.com/v3/static/mcaptcha/altcha-index.js?v={INF_V}" defer></script>
    <script src="https://newsletter.infomaniak.com/v3/static/webform_index.js?v={INF_V}"></script>
    <div class="inf-submit"><input type="submit" class="btn dark" value="{L("S’abonner", "Subscribe")}"></div>
    <p class="inf-rgpd fine">{L("Votre adresse sert uniquement à vous envoyer la lettre institutionnelle du CIAP. Désinscription à tout moment par le lien présent dans chaque message.", "Your address is used only to send you the IACP institutional newsletter. Unsubscribe at any time with the link in every message.")}</p>
  </div>
</div>
</form>'''
DIF_FORM = nouv_form if NOUVELLES_PRETES else (lambda id, en=False: DIF_FORM_ATTENTE.format(id=id))

# ------------------------------------------------------------------ cartographie (données du 30 déc. 2026)
# Trois informations distinctes, jamais confondues :
#  1. sociétés affiliées à la FISP (répertoire officiel de la FISP, data/carte.json) -> rouge ;
#  2. initiatives, institutions et ressources recensées (répertoire des sites publié, Observatoire) -> jaune ;
#  3. affiliation au CIAP : affichée seulement si le bureau l'a validée (aucune dans les données actuelles).
CARTE = json.loads((R / 'data/carte.json').read_text(encoding='utf-8'))
def couverture():
    m = {}
    for c in CARTE['countries'].values():
        m[c['country_fr']] = {'en': c['country_en'], 'fisp': [f['name'] for f in c['fisp_societies']], 'res': 0, 'inst': [], 'ciap': c['ciap_affiliations']}
    for e in repertoire.PUB:
        if e['country_fr'] in m: m[e['country_fr']]['res'] += 1
    for x in INST:
        for p in re.split(r'\s*·\s*', x['pays']):
            p = 'RDC' if p == 'RD Congo' else p
            if p in m:
                m[p]['inst'].append(x['nom'])
                if x['affiliation_fisp'] == 'membre_verifie' and x['nom'] not in m[p]['fisp'] and not any(x['nom'].split(' (')[0].lower() in f.lower() for f in m[p]['fisp']): pass
    return m
COUV = couverture()
def etat(c): return 'fisp' if c['fisp'] else ('encours' if (c['res'] or c['inst']) else 'nd')
def info(n, c, en):
    L = (lambda f, e_: e_) if en else (lambda f, e_: f)
    t = []
    if c['fisp']: t += [L('Société affiliée à la FISP : ', 'FISP-affiliated society: ') + f for f in c['fisp']]
    if c['res']: t.append(L(f'{c["res"]} ressource{"s" if c["res"] > 1 else ""} web vérifiée{"s" if c["res"] > 1 else ""}', f'{c["res"]} checked web resource{"s" if c["res"] > 1 else ""}'))
    if c['inst'] and not c['fisp']: t.append(L('Initiative ou institution recensée', 'Initiative or institution listed'))
    if not t: t.append(L('Pas encore de donnée vérifiée', 'No checked data yet'))
    return (c['en'] if en else n), t
STATS = {'res': len(repertoire.PUB), 'res_pays': sum(1 for c in COUV.values() if c['res']), 'fisp': sum(len(c['fisp']) for c in COUV.values()), 'fisp_pays': sum(1 for c in COUV.values() if c['fisp']),
         'ciap': sum(len(c['ciap']) for c in COUV.values()), 'pays': sum(1 for c in COUV.values() if etat(c) != 'nd')}

def colorer(svg, en, tip):
    k = [0]
    def rep(m):
        t = m.group(0); n = re.search(r'data-c="([^"]+)"', t)
        if not n or n.group(1) not in COUV: return t
        c = COUV[n.group(1)]; e = etat(c); nom, lignes = info(n.group(1), c, en)
        if e != 'nd': k[0] += 1
        t = re.sub(r'class="[^"]*"', f'class="c {e}{" isl" if t.startswith("<circle") else ""}"' + (f' style="--i:{k[0]}"' if e != 'nd' else ''), t, count=1)
        tag = t[1:t.index(' ')]
        t = t.replace('<' + tag, f'<{tag} tabindex="0" aria-label="{esc(nom)} : {esc(" ; ".join(lignes))}"' + (f' role="button" data-tip="{esc(" | ".join(lignes))}"' if tip else ''), 1)
        if not tip: t = (t[:-2] + '>' if t.endswith('/>') else t) + f'<title>{esc(nom)} — {esc(" ; ".join(lignes))}</title>' + (f'</{tag}>' if t.endswith('/>') else '')
        return t
    return re.sub(r'<(?:path|circle)[^>]*>', rep, svg)

def carte_obs(en=False):
    svg = (R / 'assets/carte-afrique.svg').read_text(encoding='utf-8')
    svg = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    svg = colorer(svg, en, False)
    lab = 'Map: philosophical presence by country according to the data available' if en else 'Carte : présence philosophique par pays selon les données disponibles'
    return svg.replace('<svg ', f'<svg class="obs-map" role="img" aria-label="{lab}" ', 1)

LEGENDE = f'''<ul class="leg">
 <li><i class="k fisp"></i>Pays comptant une société affiliée à la FISP <small>({STATS['fisp']} sociétés dans {STATS['fisp_pays']} pays, répertoire officiel de la FISP vérifié le 30 décembre 2026)</small></li>
 <li><i class="k encours"></i>Initiatives, institutions ou ressources recensées <small>(répertoire des sites et Observatoire ; ne vaut pas affiliation)</small></li>
 <li><i class="k nd"></i>Aucune donnée vérifiée pour l’instant</li>
</ul>
<p class="leg-n">Le gris signale une lacune de nos données, jamais une absence de philosophie ou d’activité scientifique. <b>Affiliation au CIAP</b> : {"aucune décision du bureau n’est encore documentée dans ces données ; elle sera indiquée séparément, après validation" if not STATS['ciap'] else f"{STATS['ciap']} sociétés affiliées (décisions validées par le bureau)"}.</p>
<p class="leg-n">{STATS['res']} ressources web vérifiées dans {STATS['res_pays']} pays · données du 30 décembre 2026 · passer sur un pays pour le détail.</p>'''

# ------------------------------------------------------------------ carte de l'accueil (2e diapositive)
def carte_hero(en=False):
    svg = (R / 'assets/carte-afrique.svg').read_text(encoding='utf-8')
    svg = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    svg = colorer(svg, en, True)
    lab = (lambda f, e: e) if en else (lambda f, e: f)
    extra = f'''<g class="hm-diaspo" aria-hidden="true">
  <path d="M40,190 C-30,170 -80,230 -110,300"/><text x="-112" y="322">{lab("Caraïbes · Amériques", "Caribbean · Americas")}</text>
  <path d="M150,20 C150,-10 190,-30 230,-34"/><text x="236" y="-30">{lab("Europe · diasporas", "Europe · diasporas")}</text>
  <path d="M555,470 C610,450 650,400 690,360"/><text x="700" y="346" text-anchor="end">{lab("Océan Indien · Asie", "Indian Ocean · Asia")}</text>
</g>
<g class="hm-pts">
  <g class="hm-pt" transform="translate(185,281)"><circle r="4.5"/><circle class="halo" r="4.5"/><text x="-8" y="22" text-anchor="end">Cotonou 1973</text></g>
  <g class="hm-pt proj" transform="translate(475,259)"><circle r="4.5"/><circle class="halo" r="4.5"/><text x="-10" y="-12" text-anchor="end">{lab("Addis-Abeba 2028 (projet)", "Addis Ababa 2028 (project)")}</text></g>
</g>'''
    svg = svg.replace('</svg>', extra + '</svg>')
    svg = re.sub(r'<svg [^>]*viewBox="[^"]*"', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-120 -45 830 715" class="hm-svg" role="img" aria-label="{lab("Carte : présence philosophique en Afrique (sociétés affiliées à la FISP, initiatives et ressources recensées) ; passer sur un pays pour le détail", "Map: philosophical presence in Africa (FISP-affiliated societies, initiatives and resources listed); hover over a country for details")}"', svg, count=1)
    leg = (f'<ul class="hm-leg"><li><i class="k fisp"></i>{lab("Société affiliée à la FISP (répertoire officiel)", "FISP-affiliated society (official directory)")}</li>'
           f'<li><i class="k encours"></i>{lab("Initiative, institution ou ressource recensée", "Initiative, institution or resource listed")}</li>'
           f'<li><i class="k nd"></i>{lab("Pas encore de donnée", "No data yet")}</li></ul>')
    return (f'<div class="hm" data-href="observatoire.html">{svg}<div class="hm-tip" role="status" aria-live="polite" hidden></div>{leg}'
            f'<a class="hm-more lk" href="observatoire.html">{lab("Explorer l’Observatoire →", "Explore the Observatory →")}</a></div>')

# ------------------------------------------------------------------ accueil
# Message du président (1er janvier 2027) : bloc d'accueil ; le texte intégral est sur circulaire-2027.html (page statique)
PRESIDENT = '''<section class="pres" id="message-du-president" aria-labelledby="pres-h">
  <div class="wrap pres-grid">
    <figure>
      <img src="assets/circulaire-2027/Elimane-Kane.jpg" alt="Abdoulaye Élimane Kane, président du CIAP" width="600" height="399">
      <figcaption><strong>Pr Abdoulaye Élimane Kane</strong><br>Président du CIAP<br><span class="cred">Photo : SenePlus/Badji</span></figcaption>
    </figure>
    <div>
      <div class="eyebrow">Message du président · 1ᵉʳ janvier 2027</div>
      <h2 id="pres-h">Le CIAP : pour un réseau panafricain de philosophie</h2>
      <p class="lead">Fondé à Cotonou le 3 janvier 1973 à l’initiative de Paulin J. Hountondji et de collègues de plusieurs pays africains, le Conseil interafricain de philosophie (CIAP) a pour vocation de renforcer les échanges et les collaborations scientifiques entre les philosophes du continent.</p>
      <p class="sig">Pr Abdoulaye Élimane Kane, président du Conseil Inter-Africain de Philosophie</p>
      <div class="pres-links">
        <a class="btn" href="circulaire-2027.html">Lire le message complet</a>
        <a class="btn ghost" href="circulaire-2027.html#voeux">Vœux 2027</a>
      </div>
    </div>
    <a class="pres-voeux" href="circulaire-2027.html#voeux">
      <img src="assets/circulaire-2027/Voeux-2027.png" alt="Carte de vœux 2027 du CIAP : Bonne année 2027" width="3000" height="1800" loading="lazy">
      <span>La carte de vœux 2027 du CIAP</span>
    </a>
  </div>
</section>
'''

def accueil():
    s = (ORIG / 'index.html').read_text(encoding='utf-8')
    hero = re.search(r'<section class="hero">.*?</section>', s, re.S).group(0)
    grid = re.search(r'<div class="grid">.*?</div>\s*</div>\s*</div>(?=\s*<div class="strip">)', hero, re.S).group(0)
    strip = re.search(r'<div class="strip">.*?</div>\s*</div>(?=\s*</div>\s*</section>)', hero, re.S).group(0)
    slide2 = f'''<div class="grid g2">
      <div>
        <div class="eyebrow">Conseil Inter-Africain de Philosophie · Cotonou, 1973</div>
        <h1>L’Afrique <em>des philosophies</em></h1>
        <p class="sig">Fédérer. Représenter. Relier.</p>
        <p class="lead">Les colloques, appels à contributions, bourses et publications de la philosophie africaine, sur le continent et dans les diasporas, vérifiés par le CIAP et diffusés gratuitement.</p>
        <div class="cta">
          <a class="btn white" href="diffusion.html">S’abonner aux annonces {ARROW}</a>
          <a class="btn line" href="observatoire.html">L’Observatoire</a>
        </div>
      </div>
      {carte_hero()}
    </div>'''
    slide3 = f'''<div class="grid g3">
      <div>
        <div class="eyebrow">Cotonou · février 2025</div>
        <h1>Hommage à <em>Paulin J. Hountondji</em></h1>
        <p class="sig">Une mémoire fondatrice, une pensée vivante.</p>
        <p class="lead">Initiateur et premier secrétaire général du CIAP en 1973, Paulin J. Hountondji (1942-2024) a été célébré à Cotonou lors d’un colloque international. Le numéro de relance de <i>Conséquence</i> lui est consacré.</p>
        <div class="cta">
          <a class="btn white" href="espace-hountondji.html">L’Espace Hountondji {ARROW}</a>
          <a class="btn line" href="medias.html#gal">Cotonou 2025 en images</a>
        </div>
      </div>
    </div>'''
    new_hero = f'''<section class="hero hs" aria-roledescription="carrousel" aria-label="À la une">
  <div class="hs-bg2" aria-hidden="true"></div>
  <div class="hs-bg3" aria-hidden="true"></div>
  <div class="wrap">
    <div class="hs-track">
      <div class="hs-slide on" role="group" aria-roledescription="diapositive" aria-label="1 sur 3">{grid}</div>
      <div class="hs-slide" role="group" aria-roledescription="diapositive" aria-label="2 sur 3">{slide2}</div>
      <div class="hs-slide" role="group" aria-roledescription="diapositive" aria-label="3 sur 3">{slide3}</div>
    </div>
    <div class="hs-nav"><button type="button" class="hs-dot on" aria-label="Diapositive 1"></button><button type="button" class="hs-dot" aria-label="Diapositive 2"></button><button type="button" class="hs-dot" aria-label="Diapositive 3"></button><button type="button" class="hs-pause" aria-label="Mettre en pause le défilement">❚❚</button></div>
    {strip}
  </div>
</section>'''
    evs = ''.join(ev_row(e) for e in sort_ev(EVTS)[:4])
    ajout = '\n' + PRESIDENT.rstrip('\n') + f'''
<section class="difband" id="diffusion" aria-labelledby="dif-h">
  <div class="wrap difband-in">
    <div><div class="eyebrow">African Philosophy Diffusion</div><h2 id="dif-h">Diffusion scientifique <em>en philosophie africaine</em></h2>
      <p>La liste d’annonces du CIAP, modérée avant chaque envoi : appels à contributions, colloques, séminaires, publications et bourses, en français et en anglais, directement dans votre messagerie.</p>
      <div class="cta2" style="margin:22px 0 0">{LISTE_BTN}</div></div>
    <div class="nouv"><h3><i>Nouvelles du CIAP</i></h3><p>La lettre d’information du Conseil.</p>{DIF_FORM("em-acc")}<a class="lk" href="diffusion.html#nouvelles">À propos de la lettre →</a></div>
  </div>
</section>
<section class="evobs" aria-labelledby="ev-h">
  <div class="wrap evobs-in">
    <div><div class="eyebrow">Agenda scientifique</div><h2 id="ev-h">Prochains <em>rendez-vous</em></h2>
      <ul class="evs">{evs}</ul>
      <p class="more"><a class="lk" href="agenda.html">Tout l’agenda →</a> <a class="lk" href="diffusion.html#proposer">Annoncer un événement →</a> <a class="lk" href="repertoire-sites.html">Répertoire des sites →</a></p></div>
    <a class="obs-card" href="observatoire.html"><div class="eyebrow">Observatoire</div><h3>La carte des sociétés de philosophie</h3>
      {carte_obs()}<span class="lk">Explorer la carte et le répertoire →</span></a>
  </div>
</section>'''
    s = s.replace(hero, new_hero + ajout, 1)
    s = re.sub(r'<div class="une">.*?</div>\s*</div>\s*</section>', lambda m: publications.UNE + '\n  </div>\n</section>', s, count=1, flags=re.S)
    s = s.replace('<section class="eth-sec">', '<section class="eth-sec" id="ethiopie-2032">', 1)
    # hommage à Tanella Boni : un extrait sur l'accueil, le texte intégral sur sa page
    s = re.sub(r'(<div class="exergue" id="exg">.*?)<div class="more">.*?</div>\s*(<div class="sig">)', r'\1\2', s, count=1, flags=re.S)
    s = s.replace('<button class="tog" id="tog">Lire le texte intégral</button>', '<a class="tog" href="tanella-boni.html">Lire l’hommage intégral →</a>', 1)
    finir(s, 'index.html')

# ------------------------------------------------------------------ nouvelles pages
# ------------------------------------------------------------------ agenda scientifique (FR et EN à égalité)
from commun import TYPES_EN, MODAL, MODAL_EN, LANGUES, DISCIPLINES, REGIONS, region_de, pays
EN_MAIN = {}   # pages dont la version anglaise est écrite ici (et non traduite par dictionnaire) : nom -> {main, _title, _desc}

def lab(d, k, en): v = d.get(k); return (v[1] if en else v[0]) if isinstance(v, tuple) else (v or k)
def typ(t, en): return (TYPES_EN if en else TYPES).get(t, t)
LIEU_EN = {'À préciser': 'To be confirmed', 'En ligne': 'Online', 'Afrique et diasporas': 'Africa and the diasporas'}
def lieu_de(e, en):
    x = ', '.join(v for v in [(LIEU_EN.get(e.get('lieu'), e.get('lieu')) if en else e.get('lieu')), pays(e.get('pays'), en)] if v)
    return x or ('To be confirmed' if en else 'À préciser')

def ev_card(e, en):
    st = STATUT.get(e['statut_evenement'], ('', ''))[1 if en else 0]
    res = e.get('resume_en' if en else 'resume_fr') or ''
    ech = (f'<span class="ev-e" data-e="{e["echeance"]}">{"Deadline" if en else "Date limite"} : {fdate(e["echeance"], en)}</span>' if e.get('echeance') else '')
    meta = ' · '.join(x for x in [lieu_de(e, en), typ(e['type'], en), (MODAL_EN if en else MODAL).get(e.get('modalite'))] if x)
    grp = 'confirme' if e['statut_evenement'] == 'confirme' else 'annule' if e['statut_evenement'] in ('annule', 'reporte') else 'prepa'
    q = ' '.join(x for x in [e['titre_original'], e.get('resume_fr'), e.get('resume_en'), e['organisateur'], e.get('lieu'), e.get('pays'), pays(e.get('pays'), True)] if x).lower()
    attrs = (f'data-r="{region_de(e)}" data-s="{grp}" data-e="{e.get("echeance") or ""}" data-q="{esc(q)}" '
             f'data-d="{e.get("date_debut") or ""}" data-f="{e.get("date_fin") or e.get("date_debut") or ""}" data-p="{esc(e.get("pays") or "")}" '
             f'data-l="{" ".join(e.get("langues") or [])}" data-di="{" ".join(e.get("disciplines") or [])}" data-t="{e["type"]}" data-m="{e.get("modalite") or ""}"')
    return (f'<li {attrs}><a href="evenements/{e["id"]}.html"><span class="ev-d">{esc(fperiode(e, en))}</span>'
            f'<span class="ev-t">{ech}<b lang="{(e.get("langues") or ["fr"])[0] if (e.get("langues") or ["fr"])[0] in ("fr", "en", "pt", "ar", "es") else "fr"}">{ital(esc(e["titre_original"]))}</b>'
            f'<span class="ev-r">{ital(esc(res))}</span><small>{esc(meta)}</small></span>'
            f'<span class="ev-s s-{e["statut_evenement"]}">{st}</span></a></li>')

def filtres(en):
    def sel(nom, label, opts):
        o = ''.join(f'<option value="{esc(v)}">{esc(t)}</option>' for v, t in opts)
        return f'<label>{label}<select data-f="{nom}"><option value="">{"All" if en else "Tous"}</option>{o}</select></label>'
    per = [('avenir', 'Upcoming' if en else 'À venir'), ('30', 'Next 30 days' if en else '30 prochains jours'), ('90', 'Next 3 months' if en else '3 prochains mois'),
           ('365', 'Next 12 months' if en else '12 prochains mois'), ('passe', 'Archives (past)' if en else 'Archives (passés)'), ('tout', 'All dates' if en else 'Toutes les dates')]
    o_per = ''.join(f'<option value="{v}"{" selected" if v == "avenir" else ""}>{t}</option>' for v, t in per)
    ps = sorted({e['pays'] for e in EVTS if e.get('pays')}, key=lambda p: pays(p, en))
    ls = [k for k in LANGUES if any(k in (e.get('langues') or []) for e in EVTS)]
    ds = [k for k in DISCIPLINES if any(k in (e.get('disciplines') or []) for e in EVTS)]
    ts = sorted({e['type'] for e in EVTS}, key=lambda t: typ(t, en))
    ms = [k for k in ('presentiel', 'en_ligne', 'mixte') if any(e.get('modalite') == k for e in EVTS)]
    rs = [k for k in REGIONS if any(region_de(e) == k for e in EVTS)]
    sts = [('ouvert', 'Open calls' if en else 'Appels ouverts'), ('confirme', 'Confirmed events' if en else 'Événements confirmés'), ('prepa', 'Projects in preparation' if en else 'Projets en préparation')]
    return (f'<form class="agf" id="agf" aria-label="{"Filter the calendar" if en else "Filtrer l’agenda"}">'
            f'<label class="agq">{"Search" if en else "Rechercher"}<input type="search" data-f="q" placeholder="{"Title, organiser, city…" if en else "Titre, organisateur, ville…"}"></label>'
            f'<label>{"Dates" if en else "Période"}<select data-f="per">{o_per}</select></label>'
            + sel('s', 'Status' if en else 'Statut', sts)
            + sel('r', 'Region' if en else 'Région', [(k, lab(REGIONS, k, en)) for k in rs])
            + sel('p', 'Country' if en else 'Pays', [(p, pays(p, en)) for p in ps])
            + sel('l', 'Language' if en else 'Langue', [(k, lab(LANGUES, k, en)) for k in ls])
            + sel('di', 'Discipline', [(k, lab(DISCIPLINES, k, en)) for k in ds])
            + sel('t', 'Type of event' if en else 'Type d’événement', [(t, typ(t, en)) for t in ts])
            + sel('m', 'Format' if en else 'Modalité', [(k, (MODAL_EN if en else MODAL)[k]) for k in ms])
            + f'<button type="reset" class="lk">{"Reset" if en else "Réinitialiser"}</button></form>'
            f'<p class="agn" id="agn" aria-live="polite" data-un="{"announcement" if en else "annonce"}" data-pl="{"announcements" if en else "annonces"}"></p>'
            f'<p class="agv" id="agv" hidden>{"No announcement matches these filters." if en else "Aucune annonce ne correspond à ces filtres."}</p>')

def dates_limites(en):
    xs = sorted([e for e in EVTS if e.get('echeance') and e['echeance'] >= TODAY], key=lambda e: e['echeance'])
    if not xs: return ''
    li = ''.join(f'<li data-e="{e["echeance"]}"><a href="evenements/{e["id"]}.html"><span class="dl-d">{fdate(e["echeance"], en)}</span><span class="dl-t"><b>{ital(esc(e["titre_original"]))}</b><small>{esc(lieu_de(e, en))} · {esc(typ(e["type"], en))}</small></span><span class="dl-j"></span></a></li>' for e in xs)
    return f'<div class="dl"><h2>{"Upcoming deadlines" if en else "Dates limites à venir"}</h2><ul>{li}</ul></div>'

def agenda_main(en):
    rows = ''.join(ev_card(e, en) for e in sort_ev(EVTS))
    if en:
        hero = phero('News', 'Scientific <em>calendar</em>', 'Calls for papers, conferences, lectures, seminars, publications, grants and events in African philosophy and African studies, on the continent, in the Caribbean and in the diasporas. Every entry is checked by CIAP and summarised in French and English.', '<a href="./agenda.html" hreflang="fr" lang="fr">Version française</a> · Calendar')
        prop = '<div class="propose"><div><h3>Announce an event</h3><p>Once approved by CIAP, an announcement appears in the calendar and is sent to the African Philosophy Diffusion list.</p></div><a class="btn red" href="diffusion.html#proposer">Submit an announcement</a></div>'
    else:
        hero = phero('Actualités', 'Agenda <em>scientifique</em>', 'Appels à contributions, colloques, conférences, séminaires, publications, bourses et événements en philosophie africaine et en études africaines, sur le continent, dans les Caraïbes et les diasporas. Chaque fiche est vérifiée par le CIAP et résumée en français et en anglais.', '<a href="en/agenda.html" hreflang="en" lang="en">English version</a> · Agenda')
        prop = '<div class="propose"><div><h3>Annoncer un événement</h3><p>Une fois validée par le CIAP, l’annonce paraît dans l’agenda et part sur la liste African Philosophy Diffusion.</p></div><a class="btn red" href="diffusion.html#proposer">Proposer une annonce</a></div>'
    return hero + f'''
<section>
  <div class="wrap">
    {dates_limites(en)}
    {filtres(en)}
    <ul class="evs evs2" id="evl">{rows}</ul>
    {prop}
  </div>
</section>'''

def fiche_main(e, en):
    L = (lambda f, n: n) if en else (lambda f, n: f)
    st = STATUT[e['statut_evenement']][1 if en else 0]
    langs = ', '.join(lab(LANGUES, k, en) for k in (e.get('langues') or [])) or L('À préciser', 'To be confirmed')
    dis = ', '.join(lab(DISCIPLINES, k, en) for k in (e.get('disciplines') or [])) or '—'
    SRC_EN = {'Agenda du site du CIAP': 'IACP website calendar', 'Page Cap sur Tokyo 2028 du CIAP': 'IACP page “Road to Tokyo 2028”', 'Hommage du CIAP à Tanella Boni': 'IACP tribute to Tanella Boni'}
    src = ''.join(f'<li><a href="{esc(x["url"])}">{esc((x.get("libelle_en") or SRC_EN.get(x.get("libelle"), x.get("libelle"))) if en else x.get("libelle") or x["url"])}</a></li>' for x in e['sources'])
    acts = (f'<a class="btn red" href="{esc(e["lien_officiel"])}" target="_blank" rel="noopener">{L("Lien officiel", "Official link")}</a>' if e.get('lien_officiel') else '') + \
           (f'<a class="btn dark" href="{esc(e["lien_inscription"])}" target="_blank" rel="noopener">{L("S’inscrire", "Register")}</a>' if e.get('lien_inscription') else '') + \
           (f'<a class="btn dark" href="evenements/{e["id"]}.ics" download>{L("Ajouter à mon agenda", "Add to my calendar")}</a>' if e.get('date_debut') else '')
    autre = (f'<a href="./evenements/{e["id"]}.html" hreflang="fr" lang="fr">Version française</a>' if en else f'<a href="en/evenements/{e["id"]}.html" hreflang="en" lang="en">English version</a>')
    hero = phero(f'{typ(e["type"], en)} · {st}', f'<span lang="{(e.get("langues") or ["fr"])[0] if (e.get("langues") or ["fr"])[0] in ("fr","en") else "fr"}">{ital(esc(e["titre_original"]))}</span>',
                 ital(esc(e.get('resume_en' if en else 'resume_fr') or '')), f'{autre} · <a href="agenda.html">{L("Agenda", "Calendar")}</a>')
    return hero + f'''
<section>
  <div class="wrap evp">
    <dl class="fiche"><dt>{L("Titre original", "Original title")}</dt><dd>{ital(esc(e["titre_original"]))}</dd>
      <dt>Dates</dt><dd>{esc(fperiode(e, en))}</dd><dt>{L("Lieu", "Venue")}</dt><dd>{esc(lieu_de(e, en))}</dd>
      <dt>{L("Modalité", "Format")}</dt><dd>{(MODAL_EN if en else MODAL).get(e.get("modalite"))}</dd><dt>{L("Organisateur", "Organiser")}</dt><dd>{ital(esc(e["organisateur"]))}</dd>
      <dt>{L("Langues", "Languages")}</dt><dd>{esc(langs)}</dd><dt>Discipline{"s" if len(e.get("disciplines") or []) > 1 else ""}</dt><dd>{esc(dis)}</dd>
      <dt>{L("Échéance", "Deadline")}</dt><dd>{fdate(e["echeance"], en) if e.get("echeance") else "—"}</dd>
      <dt>{L("Statut", "Status")}</dt><dd>{st}</dd><dt>{L("Vérifié le", "Checked on")}</dt><dd>{fdate(e["date_verification"], en)}</dd></dl>
    <div><div class="cta2">{acts}</div>
      <div class="resumes"><div lang="fr"><h3>Résumé</h3><p>{ital(esc(e.get("resume_fr") or ""))}</p></div><div lang="en"><h3>Summary</h3><p>{ital(esc(e.get("resume_en") or ""))}</p></div></div>
      <h3>{L("Source", "Source")}</h3><ul class="src">{src}</ul>
      <p class="more"><a class="lk" href="agenda.html">← {L("Tout l’agenda", "Full calendar")}</a> <a class="lk" href="diffusion.html">{L("Recevoir les annonces", "Get the announcements")} →</a> <a class="lk" href="mailto:{MAIL}?subject=Agenda%20%E2%80%94%20{e["id"]}">{L("Signaler une erreur", "Report an error")} →</a></p></div>
  </div>
</section>'''

def en_main(m): return m.replace('<a href="index.html">Accueil</a>', '<a href="index.html">Home</a>', 1)

def agenda():
    nouvelle('agenda.html', 'Agenda scientifique — CIAP', 'Agenda des appels à contributions, colloques, conférences, séminaires, publications et bourses en philosophie africaine et en études africaines, résumés en français et en anglais.', agenda_main(False))
    EN_MAIN['agenda.html'] = {'main': en_main(agenda_main(True)), '_title': 'Scientific calendar — IACP', '_desc': 'Calendar of calls for papers, conferences, lectures, seminars, publications and grants in African philosophy and African studies, summarised in French and English.'}
    for e in EVTS:
        lieu = lieu_de(e, False)
        if e.get('date_debut'):
            fin = datetime.date.fromisoformat(e.get('date_fin') or e['date_debut']) + datetime.timedelta(days=1)
            ics = '\r\n'.join(['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//CIAP//Agenda//FR', 'BEGIN:VEVENT', f'UID:{e["id"]}@ciapphilo.org', f'DTSTAMP:{TODAY.replace("-", "")}T000000Z',
                f'DTSTART;VALUE=DATE:{e["date_debut"].replace("-", "")}', f'DTEND;VALUE=DATE:{fin.isoformat().replace("-", "")}', f'SUMMARY:{e["titre_original"]}', f'LOCATION:{lieu}',
                f'URL:{e.get("lien_officiel") or SITE + "/evenements/" + e["id"] + ".html"}', 'END:VEVENT', 'END:VCALENDAR', ''])
            (R / 'evenements').mkdir(exist_ok=True); (R / f'evenements/{e["id"]}.ics').write_text(ics, encoding='utf-8')
        ld = {"@context": "https://schema.org", "@type": "Event", "name": e['titre_original'], "description": e.get('resume_fr'), "location": {"@type": "Place", "name": lieu},
              "organizer": {"@type": "Organization", "name": e['organisateur']}, "inLanguage": e.get('langues') or [],
              "eventAttendanceMode": "https://schema.org/" + {"presentiel": "OfflineEventAttendanceMode", "en_ligne": "OnlineEventAttendanceMode", "mixte": "MixedEventAttendanceMode"}.get(e.get('modalite'), "OfflineEventAttendanceMode"),
              "eventStatus": "https://schema.org/" + {"annule": "EventCancelled", "reporte": "EventPostponed"}.get(e['statut_evenement'], "EventScheduled")}
        if e.get('lien_officiel'): ld['url'] = e['lien_officiel']
        if e.get('date_debut'): ld['startDate'] = e['date_debut']
        if e.get('date_fin'): ld['endDate'] = e['date_fin']
        name = f'evenements/{e["id"]}.html'
        fm = (lambda en: journee_main(e, en)) if e['id'] == JE_ID else (lambda en: fiche_main(e, en))
        if e['id'] == JE_ID:
            ld['performer'] = {"@type": "Person", "name": "Souleymane Bachir Diagne"}; ld['image'] = SITE + '/' + e['visuels']['affiche_img']
        nouvelle(name, f'{e["titre_original"]} — Agenda du CIAP', f'{e["titre_original"]} · {fperiode(e)} · {lieu}. {e.get("resume_fr") or ""}'[:300], fm(False), ld=ld, depth=1)
        EN_MAIN[name] = {'main': en_main(fm(True)), '_title': f'{e["titre_original"]} — IACP calendar', '_desc': f'{e["titre_original"]} · {fperiode(e, True)} · {lieu_de(e, True)}. {e.get("resume_en") or ""}'[:300]}

# ------------------------------------------------------------------ African Philosophy Diffusion (FR et EN à égalité)
# Le groupe Google est géré par le CIAP ; le site ne fait qu'y renvoyer (aucune donnée d'abonné ne passe par le site).
APD = 'african-philosophy-diffusion@googlegroups.com'
APD_URL = 'https://groups.google.com/g/african-philosophy-diffusion'
APD_ACTIONS = [  # (clé, libellé FR, libellé EN, lien, aide FR, aide EN)
 ('sub', 'S’abonner', 'Subscribe', APD_URL, 'Sur la page du groupe (compte Google).', 'On the group page (Google account).'),
 ('mail', 'S’abonner par e-mail', 'Subscribe by email', 'mailto:african-philosophy-diffusion+subscribe@googlegroups.com', 'Sans compte Google : envoyez un message vide, puis confirmez.', 'No Google account needed: send an empty message, then confirm.'),
 ('post', 'Soumettre une annonce', 'Submit an announcement', f'mailto:{APD}', 'Relue par le CIAP avant toute diffusion.', 'Reviewed by CIAP before it is sent.'),
 ('browse', 'Consulter les annonces', 'Browse announcements', APD_URL, 'Les annonces déjà diffusées, en ligne.', 'Announcements already sent, online.'),
 ('unsub', 'Se désabonner', 'Unsubscribe', 'mailto:african-philosophy-diffusion+unsubscribe@googlegroups.com', 'Un message vide suffit.', 'An empty message is enough.'),
]
# Adresse institutionnelle prévue pour une future redirection vers le groupe : NE PAS afficher ni utiliser
# tant qu'elle n'a pas été créée, configurée et testée chez Infomaniak (passer alors DIFFUSION_MAIL_ACTIVE à True).
DIFFUSION_MAIL = 'diffusion@ciapphilo.org'
DIFFUSION_MAIL_ACTIVE = False
SUBMIT_TO = DIFFUSION_MAIL if DIFFUSION_MAIL_ACTIVE else APD

def apd_btns(en, keys=('sub', 'mail')):
    out = ''
    for k, fr, eng, href, _, _ in APD_ACTIONS:
        if k not in keys: continue
        ext = ' target="_blank" rel="noopener"' if href.startswith('http') else ''
        out += f'<a class="btn {"red" if k == "sub" else "dark" if k == "mail" else "line2"}" href="{href}"{ext}>{eng if en else fr}{" " + ARROW if k == "sub" else ""}</a>'
    return out

def diffusion_main(en):
    L = (lambda f, n: n) if en else (lambda f, n: f)
    acts = ''.join(f'<a class="apd-a apd-{k}" href="{href}"{" target=\"_blank\" rel=\"noopener\"" if href.startswith("http") else ""}><b>{eng if en else fr}</b><small>{hen if en else hfr}</small><span class="apd-u">{esc(href.replace("mailto:", "").replace("https://", ""))}</span></a>'
                   for k, fr, eng, href, hfr, hen in APD_ACTIONS)
    evs = ''.join(ev_card(e, en) for e in sort_ev(EVTS)[:4])
    opts = ''.join(f'<option value="{k}">{typ(k, en)}</option>' for k in TYPES)
    crumb = '<a href="./diffusion.html" hreflang="fr" lang="fr">Version française</a> · African Philosophy Diffusion' if en else '<a href="en/diffusion.html" hreflang="en" lang="en">English version</a> · African Philosophy Diffusion'
    hero = phero('African Philosophy Diffusion', L('Diffusion scientifique <em>en philosophie africaine</em>', 'Scholarly announcements <em>in African philosophy</em>'),
                 L('La liste d’annonces du CIAP : appels à contributions, colloques, conférences, séminaires, publications, bourses et événements en philosophie africaine et en études africaines, envoyés directement dans votre messagerie. Annonces en français et en anglais.',
                   'CIAP’s announcement list: calls for papers, conferences, lectures, seminars, publications, grants and events in African philosophy and African studies, sent straight to your inbox. Announcements in French and English.'), crumb)
    return hero + f'''
<section>
  <div class="wrap">
    <div class="apd-hd"><h2>{L("Rejoindre la liste", "Join the list")}</h2><p class="lead">{L("Gratuite et ouverte à toutes et à tous, indépendante de l’adhésion au CIAP.", "Free and open to everyone, whether or not you are a CIAP member.")}</p></div>
    <div class="apd-acts">{acts}</div>
    <div class="apd-mod"><img src="assets/logo-ciap-rouge.jpg" alt="CIAP – Conseil Inter-Africain de Philosophie" width="110" height="111" loading="lazy">
      <ul><li>{L("Toutes les annonces sont <b>modérées par le CIAP avant diffusion</b>.", "Every announcement is <b>moderated by CIAP before it is sent</b>.")}</li>
        <li>{L("Les adresses des abonnés ne sont <b>jamais rendues publiques</b>.", "Subscribers’ addresses are <b>never made public</b>.")}</li>
        <li>{L("Le groupe est <b>géré par le CIAP</b> (Conseil Inter-Africain de Philosophie).", "The group is <b>run by CIAP</b> (Inter-African Council for Philosophy).")}</li></ul></div>
  </div>
</section>
<section style="background:var(--paper)">
  <div class="wrap two">
    <div><h2>{L("Ce que vous recevrez", "What you will receive")}</h2>
      <ul class="tick">{"".join(f"<li>{x}</li>" for x in (["Calls for papers", "Conferences, lectures and seminars", "Publications: books, journal issues", "Grants, fellowships and mobility", "Thesis defences, schools and workshops"] if en else ["Appels à contributions", "Colloques, conférences et séminaires", "Publications : ouvrages, numéros de revues", "Bourses, financements et mobilités", "Soutenances, écoles scientifiques et ateliers"]))}</ul>
      <p>{L("En philosophie africaine et en études africaines, sur tout le continent, au Maghreb, à Madagascar et dans l’océan Indien, dans les Caraïbes et en Haïti, au Brésil et en Amérique latine, et dans les diasporas.", "In African philosophy and African studies, across the continent, the Maghreb, Madagascar and the Indian Ocean, the Caribbean and Haiti, Brazil and Latin America, and the diasporas.")}</p></div>
    <div><h2>{L("Prochaines dates de l’agenda", "Coming up in the calendar")}</h2><ul class="evs evs2">{evs}</ul>
      <p class="more"><a class="lk" href="agenda.html">{L("Tout l’agenda scientifique →", "Full scientific calendar →")}</a></p></div>
  </div>
</section>
<section id="proposer">
  <div class="wrap two">
    <div><h2>{L("Soumettre une annonce", "Submit an announcement")}</h2>
      <p class="lead">{L("Institutions, chercheurs et correspondants peuvent proposer une annonce en français ou en anglais. Le CIAP la vérifie et la valide avant de la diffuser sur la liste et de la publier dans l’agenda.", "Institutions, researchers and correspondents can submit an announcement in French or English. CIAP checks and approves it before sending it to the list and publishing it in the calendar.")}</p>
      <p>{L("Le formulaire prépare un message structuré dans votre messagerie. Vous pouvez aussi écrire directement à", "The form prepares a structured message in your email app. You can also write directly to")} <a href="mailto:{SUBMIT_TO}">{SUBMIT_TO}</a>.</p>
      <p class="note">{L("Joignez le lien officiel de l’annonce. Les affiches ne sont reproduites qu’avec l’autorisation de leurs auteurs. Une annonce validée est publique.", "Include the official link to the announcement. Posters are only reproduced with their authors’ permission. An approved announcement is public.")}</p></div>
    <form class="pf" id="pf" data-to="{SUBMIT_TO}" data-pre="{L("Annonce proposée via ciapphilo.org", "Announcement submitted via ciapphilo.org")}">
      <label>{L("Titre original de l’annonce", "Original title of the announcement")} *<input name="titre" required></label>
      <label>{L("Type", "Type")} *<select name="type" required>{opts}</select></label>
      <label>{L("Organisateur", "Organiser")} *<input name="organisateur" required></label>
      <div class="r2"><label>{L("Date de début", "Start date")}<input type="date" name="debut"></label><label>{L("Date de fin", "End date")}<input type="date" name="fin"></label></div>
      <div class="r2"><label>{L("Lieu", "Venue")}<input name="lieu"></label><label>{L("Pays", "Country")}<input name="pays"></label></div>
      <div class="r2"><label>{L("Modalité", "Format")}<select name="modalite"><option value="">—</option>{"".join(f"<option>{v}</option>" for k, v in (MODAL_EN if en else MODAL).items() if k)}</select></label><label>{L("Langue(s)", "Language(s)")}<input name="langues" placeholder="{L("français, anglais…", "French, English…")}"></label></div>
      <label>{L("Échéance éventuelle", "Deadline, if any")}<input type="date" name="echeance"></label>
      <label>{L("Lien officiel", "Official link")} *<input type="url" name="source" required placeholder="https://"></label>
      <label>{L("Résumé", "Summary")} *<textarea name="presentation" rows="5" required></textarea></label>
      <label class="cons"><input type="checkbox" required> <span>{L("Je sais qu’une fois validée, l’annonce sera publique.", "I understand that once approved, the announcement will be public.")}</span></label>
      <button class="btn red" type="submit">{L("Préparer le message", "Prepare the message")}</button>
    </form>
  </div>
</section>
<section id="nouvelles" style="background:var(--paper)">
  <div class="wrap"><div class="nouv box"><h3>{L("Et les <i>Nouvelles du CIAP</i>", "And <i>Nouvelles du CIAP</i>")}</h3><p>{L("Un service distinct de la liste : la lettre d’information du Conseil (vie du CIAP, revue <i>Conséquence</i>, rendez-vous).", "A separate service from the list: the Council’s newsletter (CIAP news, <i>Conséquence</i> journal, events).")}</p>
    {DIF_FORM("em-dif", en)}</div></div>
</section>'''

def diffusion():
    nouvelle('diffusion.html', 'African Philosophy Diffusion — diffusion scientifique en philosophie africaine · CIAP',
             'Abonnez-vous à African Philosophy Diffusion, la liste modérée du CIAP : appels à contributions, colloques, séminaires, publications et bourses en philosophie africaine et en études africaines.', diffusion_main(False))
    EN_MAIN['diffusion.html'] = {'main': en_main(diffusion_main(True)), '_title': 'African Philosophy Diffusion — scholarly announcements in African philosophy · IACP',
                                 '_desc': 'Subscribe to African Philosophy Diffusion, CIAP’s moderated list: calls for papers, conferences, seminars, publications and grants in African philosophy and African studies.'}

def observatoire():
    REG = {'ouest': 'Afrique de l’Ouest', 'centre': 'Afrique centrale', 'est': 'Afrique de l’Est', 'australe': 'Afrique australe', 'nord': 'Afrique du Nord et Maghreb', 'pan': 'Réseaux panafricains, internationaux et diasporiques'}
    FISP = {'inconnu': 'Non renseignée', 'membre_declare': 'Membre (déclaré, à vérifier)', 'membre_verifie': 'Affiliée (répertoire officiel de la FISP)', 'non_membre': 'Non membre'}
    CIAP = {'a_confirmer': 'À confirmer', 'demarche_en_cours': 'Démarche en cours', 'membre_valide': 'Membre'}
    rep = ''
    for r, lab in REG.items():
        xs = [x for x in INST if x['region'] == r]
        if not xs: continue
        rep += f'<h3 class="reg">{lab}</h3><ul class="fiches">' + ''.join(
            f'<li><span class="pays">{esc(x["pays"])}</span><b>{esc(x["nom"])}</b><p>{ital(x["presentation"])}</p>'
            f'<dl><dt>CIAP</dt><dd>{CIAP[x["affiliation_ciap"]]}</dd><dt>FISP</dt><dd>{FISP[x["affiliation_fisp"]]}</dd><dt>Vérifié</dt><dd>{fdate(x["date_verification"]) if x.get("date_verification") else "à vérifier"}</dd></dl></li>'
            for x in xs) + '</ul>'
    main = phero('Observatoire', 'L’Afrique des <em>sociétés de philosophie</em>', 'Connaître et représenter les sociétés, associations, réseaux et institutions philosophiques d’Afrique, des Caraïbes et des diasporas. Chaque fiche indique sa source et sa date de vérification.', 'Observatoire') + f'''
<section class="rp-band"><div class="wrap"><div class="propose" style="margin-top:0"><div><div class="eyebrow">Nouveau · ressources numériques</div><h3>Les lieux de la philosophie en Afrique</h3><p>{len(repertoire.PUB)} sites de départements, sociétés, centres de recherche, collectifs et réseaux, classés par pays, avec lien direct et date de vérification.</p></div><a class="btn red" href="repertoire-sites.html">Ouvrir le répertoire des sites</a></div></div></section>
<section>
  <div class="wrap two obs">
    <div><h2>Cartographie</h2>{LEGENDE}<p class="note">Couverture visée : tout le continent, le Maghreb, Madagascar et les îles, les mondes anglophone, lusophone, arabophone et hispanophone, Haïti et les Caraïbes, le Brésil et l’Amérique latine, les diasporas.</p></div>
    <figure class="obs-fig">{carte_obs()}</figure>
  </div>
</section>
<section style="background:var(--paper)">
  <div class="wrap"><h2>Répertoire des institutions</h2><p class="lead">{len(INST)} fiches, reprises de l’annuaire des sociétés. Aucune organisation n’est présentée comme membre du CIAP sans validation du bureau.</p>
  {rep}
  <div class="propose"><div><h3>Une fiche à corriger, une institution à ajouter ?</h3><p>Sociétés, correspondants et chercheurs peuvent signaler une erreur ou une information obsolète.</p></div>
    <a class="btn red" href="societes.html#enregistrer">Enregistrer sa société</a></div></div>
</section>'''
    nouvelle('observatoire.html', 'Observatoire de la vie philosophique — CIAP', 'Carte et répertoire des sociétés, associations, réseaux et institutions philosophiques d’Afrique, des Caraïbes et des diasporas, avec sources et dates de vérification.', main)

def hountondji():
    main = phero('Mémoire', 'Espace <em>Hountondji</em>', 'Paulin J. Hountondji (1942-2024), initiateur et premier secrétaire général du Conseil Inter-Africain de Philosophie.', 'Espace Hountondji') + f'''
<section>
  <div class="wrap two">
    <figure class="ph-fig"><img src="assets/cotonou/tribune-1200.jpg" alt="Tribune du colloque d’hommage à Paulin J. Hountondji, Cotonou, 2025" width="1200" height="743" loading="lazy"><figcaption>Colloque international d’hommage, Cotonou, février 2025. Photo : Gilles-Christ Codjo.</figcaption></figure>
    <div><h2>Une mémoire <em>fondatrice</em></h2><p class="lead">Le 3 janvier 1973, à Cotonou, Paulin J. Hountondji fonde le CIAP avec Olu John Sodipo, Abdoulaye Elimane Kane, Kwasi Wiredu, Aloyse-Raymond Ndiaye et Henry Odera Oruka ; il en devient le premier secrétaire général.</p>
      <p>De 1985 à 1988, il compile un répertoire bibliographique de la recherche philosophique africaine. Son œuvre, attentive aux savoirs endogènes, inspire le numéro de relance de <i>Conséquence</i>. L’Espace Hountondji honore cette mémoire sans enfermer le CIAP dans une orientation philosophique exclusive.</p>
      <div class="cta2"><a class="btn dark" href="revue.html">Le numéro de <i>Conséquence</i></a><a class="btn dark" href="medias.html#gal">Cotonou 2025 en images</a></div></div>
  </div>
</section>
<section style="background:var(--paper)">
  <div class="wrap"><h2>À venir dans cet espace</h2>
    <ul class="tick cols2"><li>Documents historiques (1973-1974)</li><li>Témoignages et hommages, recueillis avec l’accord de leurs auteurs</li><li>Références bibliographiques</li><li>Photographies authentiques, après autorisation</li><li>Savoirs endogènes : ressources et débats</li></ul>
    <p class="more"><a class="lk" href="mailto:{MAIL}?subject=Espace%20Hountondji">Confier un document ou un témoignage →</a></p></div>
</section>'''
    nouvelle('espace-hountondji.html', 'Espace Hountondji — CIAP', 'Espace de mémoire consacré à Paulin J. Hountondji (1942-2024), initiateur et premier secrétaire général du Conseil Inter-Africain de Philosophie.', main,
             ld={"@context": "https://schema.org", "@type": "Person", "name": "Paulin J. Hountondji", "birthDate": "1942", "deathDate": "2024"})

# ------------------------------------------------------------------ Mémoire & archives
def hommage_tanella():
    s = (ORIG / 'index.html').read_text(encoding='utf-8')
    i = s.find('id="hommage"'); a = s.rfind('<section', 0, i); b = s.find('</section>', i) + 10
    return s[a:b]

def tanella():
    sec = hommage_tanella()
    sec = sec.replace('<section id="hommage" class="hom">', '<section id="hommage" class="hom hom-page">', 1)
    sec = sec.replace('<div class="exergue" id="exg">', '<div class="exergue open" id="exg">', 1)
    sec = sec.replace('<div class="k">En exergue</div>', '<div class="k">Hommage intégral</div>', 1)
    sec = re.sub(r'<button class="tog" id="tog">.*?</button>', '', sec, count=1)
    sec = sec.replace('<div class="more">', '<div class="more" style="max-height:none">', 1)
    sec = sec.replace('<figcaption>Tanella Boni — Salon du livre de Genève, 2012</figcaption>',
                      '<figcaption>Tanella Boni — Salon du livre de Genève, 2012. <span class="cred">Crédit photographique à préciser.</span></figcaption>', 1)
    main = phero('Mémoire &amp; archives', 'Tanella <em>Boni</em>', 'Abidjan, 20 mai 1954 — 15 septembre 2026. Philosophe, poète et romancière, figure capitale de la relance du Conseil Inter-Africain de Philosophie.', '<a href="memoire.html">Mémoire &amp; archives</a> · Tanella Boni') + sec + f'''
<section style="background:var(--paper)">
  <div class="wrap two">
    <div><h2>Rendez-vous</h2><ul class="evs evs2">{''.join(ev_card(e, False) for e in EVTS if e['id'] == 'hommage-tanella-boni-toulouse-2027')}</ul></div>
    <div><h2>Photographies</h2><p>Les photographies de cette page sont reproduites pour l’hommage. Leurs auteurs et les autorisations de reproduction restent à confirmer ; toute précision est bienvenue à <a href="mailto:{MAIL}?subject=Tanella%20Boni%20%E2%80%94%20cr%C3%A9dits">{MAIL}</a>.</p>
      <p class="more"><a class="lk" href="memoire.html">← Espace Mémoire</a> <a class="lk" href="espace-hountondji.html">Espace Hountondji →</a></p></div>
  </div>
</section>'''
    nouvelle('tanella-boni.html', 'Hommage à Tanella Boni (1954-2026) — CIAP', 'Hommage du Conseil Inter-Africain de Philosophie à Tanella Boni (1954-2026), philosophe, poète et romancière : texte intégral d’Abel Kouvouama, repères biographiques, photographies.', main,
             ld={"@context": "https://schema.org", "@type": "Person", "name": "Tanella Boni", "birthDate": "1954-05-20", "deathDate": "2026-09-15", "birthPlace": "Abidjan"})

CHRONO = [  # repères déjà publiés sur le site ; documents à authentifier
 ('3 janvier 1973', 'Fondation du CIAP à Cotonou', 'Olu John Sodipo, Abdoulaye Elimane Kane, Kwasi Wiredu, Paulin J. Hountondji, Aloyse-Raymond Ndiaye et Henry Odera Oruka.', 'le-ciap.html'),
 ('1974', 'Premier numéro de <i>Conséquence</i>', 'Il publie le préambule des statuts et les orientations philosophiques du Conseil. Exemplaire à numériser.', 'revue.html'),
 ('1981', '<i>Bulletin d’information du CIAP</i> n°2', 'Cotonou. Contenu à vérifier : piste possible pour le texte des statuts.', 'statuts.html'),
 ('1985-1988', 'Répertoire bibliographique et colloques de Dakar et de Yamoussoukro', 'Paulin J. Hountondji compile un répertoire de la recherche philosophique africaine ; les colloques préparent le <i>Manuel interafricain de philosophie</i>.', 'manuel-interafricain.html'),
 ('5 août 2024', 'Rencontre de Rome', 'Au XXVe Congrès mondial de philosophie, la rencontre qui donne naissance à la relance du CIAP.', 'tokyo-2028.html'),
 ('3-5 février 2025', 'Colloque d’hommage à Paulin J. Hountondji', 'Cotonou.', 'espace-hountondji.html'),
 ('26 juillet 2025', 'Réunion de relance', 'Élection d’un nouveau bureau et réactivation de la revue <i>Conséquence</i>.', 'le-ciap.html'),
 ('15 janvier 2026', 'Réunion du CIAP', 'Revue, site, statuts et préparation du Congrès mondial de Tokyo.', 'documents.html'),
 ('2026', 'Numéro de relance de <i>Conséquence</i>', 'Hommage à Paulin J. Hountondji.', 'revue.html'),
]

def memoire():
    cards = [('espace-hountondji.html', 'Espace Hountondji', 'Paulin J. Hountondji (1942-2024), initiateur et premier secrétaire général du CIAP.'),
             ('tanella-boni.html', 'Tanella Boni', 'Philosophe, poète et romancière (1954-2026) : l’hommage intégral du CIAP.'),
             ('medias.html#gal', 'Cotonou 2025 en images', 'Le colloque international d’hommage à Paulin J. Hountondji.'),
             ('#archives', 'Archives historiques', 'Chronologie, documents, sources et demandes de pièces.')]
    cg = ''.join(f'<a class="mem-c" href="{h}"><b>{t}</b><span>{d}</span></a>' for h, t, d in cards)
    ch = ''.join(f'<li><div class="y">{d}</div><div><h3>{t}</h3><p>{x}</p><a class="lk" href="{h}">Voir →</a></div></li>' for d, t, x, h in CHRONO)
    main = phero('Mémoire &amp; archives', 'Espace <em>Mémoire</em>', 'Les figures, les documents et les dates qui fondent le Conseil Inter-Africain de Philosophie, de Cotonou 1973 à la relance.', 'Mémoire &amp; archives') + f'''
<section><div class="wrap"><div class="mem-g">{cg}</div></div></section>
<section id="archives" style="background:var(--paper)">
  <div class="wrap two">
    <div><h2>Archives <em>historiques</em></h2><p class="lead">Une chronologie en construction. Chaque document ne sera publié qu’après authentification ; les comptes rendus de 2025 et 2026 le seront après validation du bureau, sans données personnelles inutiles.</p>
      <div class="box" style="margin-top:22px"><h3>Demandes de pièces</h3><p>Vous détenez <i>Conséquence</i> n°1 (1974), le <i>Bulletin d’information du CIAP</i> n°2 (1981), des photographies, des correspondances ou des comptes rendus anciens ? Écrivez à <a href="mailto:{MAIL}?subject=Archives%20du%20CIAP">{MAIL}</a>.</p></div></div>
    <ol class="chrono">{ch}</ol>
  </div>
</section>'''
    nouvelle('memoire.html', 'Mémoire & archives — CIAP', 'Espace Mémoire du CIAP : Paulin J. Hountondji, Tanella Boni, Cotonou 2025 et la chronologie des archives historiques du Conseil depuis 1973.', main)

# ------------------------------------------------------------------ Journée d'étude Tanella Boni (18 mars 2027)
# Contenus validés (affiche, titre, date, lieu, conférence inaugurale) publiés ; l'appel détaillé, ses modalités,
# la soumission en ligne et le PDF d'appel (épreuve) ne paraissent qu'en préproduction (CIAP_PREPROD=1).
import os
PREPROD = os.environ.get('CIAP_PREPROD') == '1'
JE_ID = 'hommage-tanella-boni-toulouse-2027'
APPEL_PDF = 'assets/documents/ciap-appel-contributions-tanella-boni-18-mars-2027.pdf'

# Textes en attente de validation (appel détaillé, Mot du président) : gardés hors du dépôt public,
# dans prive/textes_preprod.py (ignoré par git), et chargés seulement en préproduction.
APPEL, MOT = {'fr': '', 'en': ''}, {}
if PREPROD:
    sys.path.insert(0, str(R / 'prive'))
    from textes_preprod import APPEL, MOT

SOUMISSION_ACTION = 'https://formsubmit.co/ciap.philosophie@gmail.com'  # à remplacer par l’alias FormSubmit après confirmation

def form_soumission(en):
    L = (lambda f, n: n) if en else (lambda f, n: f)
    def f(n, lab, t='text', req=True, full=False, help=''):
        h = f'<span class="help">{help}</span>' if help else ''
        inp = f'<textarea name="{n}" rows="7"{" required" if req else ""}></textarea>' if t == 'area' else f'<input type="{t}" name="{n}"{" required" if req else ""}>'
        return f'<label class="fld{" full" if full else ""}"><span>{lab}{" *" if req else ""}</span>{inp}{h}</label>'
    ar = L("Bonjour, le Conseil Inter-Africain de Philosophie (CIAP) a bien reçu votre proposition pour la journée d’étude « Écriture, dignité et humanité chez Tanella Boni » (18 mars 2027). Cet accusé de réception ne vaut pas acceptation : le comité scientifique vous communiquera sa décision à partir du 19 février 2027. Vos données servent uniquement à l’examen de votre proposition.",
           "Hello, the Inter-African Council for Philosophy (IACP) has received your proposal for the study day “Écriture, dignité et humanité chez Tanella Boni” (18 March 2027). This acknowledgement is not an acceptance: the scientific committee will send its decision from 19 February 2027. Your data are used only to review your proposal.")
    return f'''<form class="sub-f" id="sub-f" action="{SOUMISSION_ACTION}" method="POST" enctype="multipart/form-data" accept-charset="UTF-8">
  <input type="hidden" name="_subject" value="{L("Proposition", "Proposal")} – Journée d’étude Tanella Boni 2027 ({L("FR", "EN")})">
  <input type="hidden" name="_template" value="table">
  <input type="hidden" name="_autoresponse" value="{ar}">
  <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
  <div class="sub-g">{f("nom", L("Nom et prénom", "Full name"))}{f("email", L("Adresse électronique", "Email address"), "email")}
  {f("affiliation", L("Affiliation (ou « indépendant »)", "Affiliation (or “independent”)"))}{f("pays", L("Pays", "Country"), req=False)}
  <label class="fld"><span>{L("Type de contribution", "Type of contribution")} *</span><select name="type"><option>{L("Communication scientifique", "Scholarly paper")}</option><option>{L("Autre (à préciser)", "Other (please specify)")}</option></select></label>
  <label class="fld"><span>{L("Langue de la proposition", "Language of the proposal")} *</span><select name="langue"><option>Français</option><option>English</option></select></label>
  {f("titre", L("Titre de la proposition", "Title of the proposal"), full=True)}
  {f("resume", L("Résumé", "Abstract"), "area", full=True, help=L("250 à 400 mots.", "250 to 400 words."))}
  {f("mots_cles", L("Mots-clés", "Keywords"), full=True, help=L("Trois à cinq, séparés par des virgules.", "Three to five, separated by commas."))}
  {f("bio", L("Notice biographique", "Biographical note"), "area", full=True, help=L("100 mots au maximum.", "Up to 100 words."))}
  <label class="fld full"><span>{L("Fichier (facultatif)", "File (optional)")}</span><input type="file" name="fichier" accept=".pdf,.doc,.docx,.odt"><span class="help">{L("PDF, Word ou ODT, 10 Mo au maximum.", "PDF, Word or ODT, 10 MB maximum.")}</span></label></div>
  <label class="chk"><input type="checkbox" name="consentement" value="oui" required> <span>{L("J’ai lu la notice sur le traitement de mes données : elles servent uniquement à l’examen de ma proposition par le comité scientifique et ne sont ajoutées à aucune liste de diffusion.", "I have read the notice on the processing of my data: it is used only for the scientific committee’s review of my proposal and is not added to any mailing list.")}</span></label>
  <button class="btn red" type="submit">{L("Envoyer la proposition", "Submit the proposal")}</button>
  <p class="help">{L("En cas de difficulté d’envoi, adressez votre proposition à", "If the form cannot be sent, email your proposal to")} <a href="mailto:ciap.philosophie@gmail.com?subject={L("Proposition%20%E2%80%93%20Journ%C3%A9e%20d%E2%80%99%C3%A9tude%20Tanella%20Boni%202027", "Proposal%20%E2%80%93%20Tanella%20Boni%20study%20day%202027")}">ciap.philosophie@gmail.com</a>.</p>
</form>'''

def journee_main(e, en):
    L = (lambda f, n: n) if en else (lambda f, n: f)
    v = e['visuels']; a = e['appel']
    btns = f'<a class="btn red" href="#soumettre">{L("Soumettre une proposition", "Submit a proposal")}</a><a class="btn yel" href="{v["affiche_pdf"]}" download type="application/pdf">{L("Télécharger l’affiche (PDF)", "Download the poster (PDF)")}</a>'
    btns += f'<a class="btn ghost" href="{APPEL_PDF}" download type="application/pdf">{L("Télécharger l’appel à contributions (PDF)", "Download the call for contributions (PDF, in French)")}</a>'
    if PREPROD:
        btns += f'<a class="btn ghost" href="#appel">{L("Lire l’appel", "Read the call")}</a>'
    autre = (f'<a href="./evenements/{e["id"]}.html" hreflang="fr" lang="fr">Version française</a>' if en else f'<a href="en/evenements/{e["id"]}.html" hreflang="en" lang="en">English version</a>')
    hero = f'''<div class="crumbs-bar"><div class="wrap crumbs"><a href="index.html">{L("Accueil", "Home")}</a> · <a href="agenda.html">{L("Agenda", "Calendar")}</a> · {L("Journée d’étude Tanella Boni", "Tanella Boni study day")} · {autre}</div></div>
<section class="phero ev">
  <div class="wrap evh">
    <div><p class="eyebrow">{L("Journée d’étude · Hommage à Tanella Boni (1954–2026)", "Study day · Tribute to Tanella Boni (1954–2026)")}</p>
      <h1>{L("Écriture, dignité et humanité chez Tanella Boni", "<span lang=\"fr\">Écriture, dignité et humanité chez Tanella Boni</span>")}</h1>
      {'' if not en else '<p class="evh-tr">Writing, Dignity and Humanity in the Work of Tanella Boni</p>'}
      <p class="evh-d"><time datetime="2027-03-18">{L("Jeudi 18 mars 2027", "Thursday, 18 March 2027")}</time> · Université Toulouse – Jean Jaurès</p>
      <p class="evh-c">{L("Conférence inaugurale", "Opening lecture")} : <b>Souleymane Bachir Diagne</b></p>
      <p class="evh-s">{L("Salle, horaires et programme détaillé à préciser.", "Room, times and detailed programme to be announced.")}</p>
      <div class="evh-b">{btns}</div></div>
    <figure class="evh-p"><img src="{v["portrait"]}" alt="{L("Portrait de Tanella Boni, dessiné au trait d’après sa photographie", "Portrait of Tanella Boni, line drawing based on her photograph")}" width="1280" height="1229"></figure>
  </div>
</section>'''
    cal = [('2027-02-05', L('Date limite de soumission', 'Submission deadline')), ('2027-02-19', L('Notification des décisions', 'Notification of decisions')),
           ('2027-03-05', L('Résumés définitifs et notices biographiques', 'Final abstracts and biographical notes')), ('2027-03-18', L('Journée d’étude, Université Toulouse – Jean Jaurès', 'Study day, Université Toulouse – Jean Jaurès'))]
    cal_li = ''.join(f'<li><b>{fdate(d, en)}</b><span>{t}</span></li>' for d, t in cal)
    statut = (L(f'L’appel à contributions est disponible en PDF. Contact : <a href="mailto:ciap.philosophie@gmail.com">ciap.philosophie@gmail.com</a>. Les propositions se soumettent avec le formulaire ci-dessous.', f'The call for contributions is available as a PDF (in French). Contact: <a href="mailto:ciap.philosophie@gmail.com">ciap.philosophie@gmail.com</a>. Proposals are submitted with the form below.'))
    statut += f' <a class="lk" href="{APPEL_PDF}" download type="application/pdf">{L("Appel à contributions (PDF, 2 pages)", "Call for contributions (PDF, 2 pages, in French)")}</a>'
    appel = (f'<div id="appel" class="appel-tx">{APPEL["en" if en else "fr"]}</div>' if PREPROD else '') + f'<h3 id="soumettre">{L("Soumettre une proposition", "Submit a proposal")}</h3>{form_soumission(en)}'
    return hero + f'''
<section class="je">
  <div class="wrap je-g">
    <div class="je-tx">
      <h2>{L("Appel à contributions", "Call for contributions")}</h2>
      <p class="je-st">{statut}</p>
      <h3>{L("Calendrier", "Timeline")}</h3><ul class="je-cal">{cal_li}</ul>
      {appel}
      <p class="note">{L("Organisation : Conseil Inter-Africain de Philosophie (CIAP).", "Organised by the Inter-African Council for Philosophy (IACP).")} <a href="tanella-boni.html">{L("Hommage à Tanella Boni", "Tribute to Tanella Boni")} →</a></p>
    </div>
    <figure class="je-aff"><a href="{v["affiche_pdf"]}" download type="application/pdf"><img src="{v["affiche_img"]}" alt="{L("Affiche de la journée d’étude « Écriture, dignité et humanité chez Tanella Boni », jeudi 18 mars 2027, Université Toulouse – Jean Jaurès", "Poster for the study day “Écriture, dignité et humanité chez Tanella Boni”, Thursday 18 March 2027, Université Toulouse – Jean Jaurès")}" width="1000" height="1414" loading="lazy"></a>
      <figcaption><a class="lk" href="{v["affiche_pdf"]}" download type="application/pdf">{L("Affiche A4 à imprimer (PDF, 2,5 Mo)", "A4 poster to print (PDF, 2.5 MB, in French)")}</a></figcaption></figure>
  </div>
</section>'''

# ------------------------------------------------------------------ Mot du président (préproduction : projet soumis à son approbation)
def mot_main(en):
    t, sal, ps, nom, fn, draft = MOT['en' if en else 'fr']
    autre = '<a href="./president.html" hreflang="fr" lang="fr">Version française</a>' if en else '<a href="en/president.html" hreflang="en" lang="en">English version</a>'
    return f'''<div class="crumbs-bar"><div class="wrap crumbs"><a href="index.html">{"Home" if en else "Accueil"}</a> · <a href="le-ciap.html">{"IACP" if en else "Le CIAP"}</a> · {t} · {autre}</div></div>
<section class="phero"><div class="wrap"><p class="eyebrow">{"The Council" if en else "Le Conseil"}</p><h1>{t}</h1><p class="lead">{nom}, {fn[0].lower() + fn[1:]}.</p></div></section>
<section class="mot"><div class="wrap mot-c">
  <p class="sub-demo">{draft}</p>
  <p class="mot-s">{sal}</p>{"".join(f"<p>{p}</p>" for p in ps)}
  <p class="mot-sig"><b>{nom}</b><br>{fn}</p>
</div></section>'''

def preprod_pages():
    if not PREPROD: return
    nouvelle('president.html', 'Mot du président — CIAP', 'Mot du président du Conseil Inter-Africain de Philosophie.', mot_main(False), noindex=True)
    EN_MAIN['president.html'] = {'main': en_main(mot_main(True)), '_title': 'President’s message — IACP', '_desc': 'Message from the President of the Inter-African Council for Philosophy.'}

def anciennes():
    for p in sorted(ORIG.glob('*.html')):
        if p.name == 'index.html': continue
        s = p.read_text(encoding='utf-8')
        ld = None
        if p.name == 'revue.html':
            ld = {"@context": "https://schema.org", "@type": "Periodical", "name": "Conséquence", "url": SITE + "/revue.html", "inLanguage": ["fr", "en"], "publisher": {"@id": SITE + "/#ciap"}}
        if p.name == 'actualites.html':
            s = publications.actualites_html(s)
            # « Prochains rendez-vous » : tiré de l'agenda ; les rendez-vous passés sont archivés d'eux-mêmes
            futurs = [e for e in sort_ev(EVTS) if not (e.get('date_fin') or e.get('date_debut')) or (e.get('date_fin') or e.get('date_debut')) >= TODAY][:6]
            li = ''.join(f'<li><div class="agd">{esc(fperiode(e))}</div><div><b><a href="evenements/{e["id"]}.html">{ital(esc(e["titre_original"]))}</a></b><span>{esc(lieu_de(e, False))}</span></div>'
                         f'<span class="tag {"f" if e["statut_evenement"] == "confirme" else "c"}">{STATUT[e["statut_evenement"]][0]}</span></li>' for e in futurs)
            s = re.sub(r'<ul class="agl">.*?</ul>', f'<ul class="agl">{li}</ul><p class="more" style="margin-top:14px"><a class="lk" href="agenda.html">Tout l’agenda scientifique →</a></p>', s, count=1, flags=re.S)
        if p.name == 'espace-membres.html':
            s = re.sub(r'<h3>Connexion</h3>.*?<p class="note">L’espace membres ouvrira prochainement\. En attendant, écrivez à contact@ciapphilo\.org\.</p>',
                       '<h3>Ouverture prochaine</h3><p>L’espace membres ouvrira après l’Assemblée générale, une fois les statuts adoptés et les cotisations fixées par le bureau. Aucune connexion n’est possible pour le moment.</p>'
                       '<p>Pour toute demande d’adhésion ou de document : <a href="mailto:contact@ciapphilo.org">contact@ciapphilo.org</a>.</p>', s, count=1, flags=re.S)
        if p.name == 'confidentialite.html':
            s = s.replace('Version de travail, à valider par le bureau avant l’activation des formulaires.', 'Version de travail mise à jour le 28 décembre 2026, après l’ouverture de la liste African Philosophy Diffusion et de la lettre <i>Nouvelles du CIAP</i> ; à valider par le bureau.', 1)
            s = s.replace('<p>Par le formulaire d’adhésion et les demandes d’accès aux articles : nom et prénom, adresse électronique, pays, institution ou société, type d’adhésion, message. Aucune donnée n’est collectée sans action volontaire de votre part.</p>',
                '<p>Par les manifestations d’intérêt pour l’adhésion, les demandes d’accès aux articles et les annonces proposées : nom et prénom, adresse électronique, pays, institution ou société, message. Ces formulaires préparent un courriel dans votre propre messagerie : le site lui-même n’enregistre rien. Par les deux abonnements décrits ci-dessous : votre adresse électronique. Aucune donnée n’est collectée sans action volontaire de votre part.</p>'
                '<h3>Deux abonnements distincts</h3>'
                '<p><b>African Philosophy Diffusion</b> (annonces scientifiques) est un groupe Google géré par le CIAP. L’inscription se fait sur la page du groupe ou par un courriel à african-philosophy-diffusion+subscribe@googlegroups.com ; les données sont traitées par Google (Google Groupes) selon ses propres conditions. Les annonces sont modérées et les adresses des abonnés ne sont pas rendues publiques ; un message proposé puis validé est publié dans les archives du groupe, avec son expéditeur.</p>'
                '<p><b><i>Nouvelles du CIAP</i></b> (lettre institutionnelle) utilise l’outil Newsletter d’Infomaniak (Suisse). L’inscription est confirmée par un courriel (double validation) ; chaque lettre contient un lien de désinscription.</p>'
                '<p>Les deux listes sont indépendantes : s’inscrire à l’une n’inscrit pas à l’autre, et le CIAP ne les fusionne pas sans votre consentement.</p>', 1)
            s = s.replace('<ul><li>Traiter les demandes d’adhésion et la gestion des membres ;</li>', '<ul><li>Répondre aux manifestations d’intérêt et, une fois l’adhésion ouverte, gérer les membres ;</li><li>diffuser les annonces scientifiques (African Philosophy Diffusion) ;</li><li>envoyer la lettre institutionnelle (<i>Nouvelles du CIAP</i>) ;</li>', 1)
            s = s.replace('<p>Les données sont réservées au secrétariat général et au bureau du CIAP. Elles ne sont ni vendues ni cédées à des tiers.</p>', '<p>Les données sont réservées au secrétariat général et au bureau du CIAP, et aux prestataires techniques nommés ci-dessus (Google pour la liste, Infomaniak pour la lettre et la messagerie). Elles ne sont ni vendues ni cédées à des tiers.</p>', 1)
            s = s.replace('durée de l’adhésion, puis trois ans, pour les membres.</p>', 'durée de l’adhésion, puis trois ans, pour les membres ; jusqu’à la désinscription pour les deux abonnements.</p>', 1)
            s = s.replace('Les polices de caractères sont chargées depuis Google Fonts. Ces services peuvent recevoir votre adresse IP.</p>', 'Les polices de caractères sont chargées depuis Google Fonts ; le formulaire de la lettre charge les scripts d’Infomaniak, avec une vérification anti-robot sans cookie publicitaire. Ces services peuvent recevoir votre adresse IP.</p>', 1)
        if p.name == 'adherer.html':
            # manifestation d'intérêt réellement envoyée (par la messagerie), distincte de l'adhésion formelle
            s = re.sub(r'<form id="f" novalidate>.*?</form>', '''<form id="mi" class="mi" data-to="contact@ciapphilo.org">
      <p class="mi-k">Manifestation d’intérêt — ce n’est pas encore une adhésion formelle</p>
      <fieldset class="mi-q"><legend>Vous écrivez</legend>
        <label><input type="radio" name="qui" value="Au nom d’une société ou d’une institution" required> Au nom d’une société ou d’une institution</label>
        <label><input type="radio" name="qui" value="À titre individuel"> À titre individuel</label></fieldset>
      <div class="row">
        <div><label for="n">Nom et prénom</label><input id="n" name="nom" required></div>
        <div><label for="e">Courriel</label><input id="e" name="courriel" type="email" required></div>
      </div>
      <div class="row">
        <div><label for="p">Pays</label><input id="p" name="pays"></div>
        <div><label for="t">Catégorie envisagée</label><select id="t" name="categorie"><option>Société ou institution</option><option>Membre individuel</option><option>Jeune chercheur</option></select></div>
      </div>
      <label for="i">Société, institution ou université</label><input id="i" name="institution">
      <label for="m">Message</label><textarea id="m" name="message" rows="3"></textarea>
      <label class="consent"><input type="checkbox" required> J’accepte que mes données soient traitées par le CIAP pour répondre à ma demande, conformément à la <a href="confidentialite.html">politique de confidentialité</a>.</label><div style="margin-top:22px"><button class="btn red" type="submit">Préparer mon message</button></div>
      <p class="note">Votre messagerie s’ouvre avec un message prêt à envoyer au secrétariat (contact@ciapphilo.org). L’adhésion formelle, avec ses cotisations, ouvrira après l’adoption des statuts et la décision du bureau ; aucun paiement n’est demandé d’ici là. Pour inscrire une société dans l’annuaire, utilisez plutôt le formulaire <a href="societes.html#enregistrer">Enregistrer sa société</a>.</p>
    </form>''', s, count=1, flags=re.S)
        if p.name == 'statuts.html':
            s = re.sub(r'(<section class="phero">.*?</section>)', lambda m: m.group(1) + '''
<section id="denomination">
  <div class="wrap two">
    <div><div class="eyebrow">Projet de statuts · Dénomination</div><h2>Un nom, <em>deux langues</em></h2>
      <p class="lead">« Il est constitué, entre les personnes morales et physiques adhérant aux présents statuts, une association dénommée Conseil inter-africain de philosophie, en abrégé CIAP, et en anglais Inter-African Council for Philosophy (IACP). »</p></div>
    <div lang="en"><div class="eyebrow">Draft statutes · Name</div><h2>One name, <em>two languages</em></h2>
      <p class="lead">“An association named Conseil inter-africain de philosophie, abbreviated CIAP, and in English Inter-African Council for Philosophy (IACP), is hereby established between the legal entities and natural persons adhering to these statutes.”</p></div>
  </div>
</section>''', s, count=1, flags=re.S)
        if p.name == 'congres.html' and 'id="ethiopie-2032"' not in s:
            s = s.replace('<section class="eth-sec">', '<section class="eth-sec" id="ethiopie-2032">', 1)
        finir(s, p.name, ld=ld, noindex=(p.name == 'espace-membres.html'))

def techniques():
    excl = {'espace-membres.html'}
    urls = ''.join(f'<url><loc>{SITE}/{p[:-10] if p.endswith("index.html") else p}</loc><lastmod>{TODAY}</lastmod></url>\n' for p in list(PAGES) + ['circulaire-2027.html'] if p not in excl)
    (R / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding='utf-8')
    (R / 'robots.txt').write_text(f'User-agent: *\nDisallow: /espace-membres.html\nDisallow: /src/\nDisallow: /tools/\nDisallow: /imports/\nDisallow: /lettres/\nDisallow: /test-nouvelles.html\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')

if __name__ == '__main__':
    accueil(); anciennes(); agenda(); diffusion(); observatoire(); hountondji(); publications.pages(nouvelle, phero); tanella(); memoire(); repertoire.pages(nouvelle, phero, EN_MAIN, en_main); preprod_pages()
    import anglais
    anglais.EXTRA.update(EN_MAIN)
    anglais.OGT.update(repertoire.OG_TITLE)
    n_ = len(repertoire.PUB)
    anglais.traductions.COMMUN.update({'Répertoire des sites': 'Directory of websites', 'Répertoire des sites →': 'Directory of websites →',
        'Ouvrir le répertoire des sites': 'Open the directory of websites', 'Nouveau · ressources numériques': 'New · digital resources',
        'Les lieux de la philosophie en Afrique': 'Philosophical spaces across Africa', 'Les sites de la philosophie en Afrique': 'Philosophy websites across Africa',
        f'{n_} sites de départements, sociétés, centres de recherche, collectifs et réseaux, classés par pays, avec lien direct et date de vérification.': f'{n_} websites of departments, societies, research centres, student groups and networks, by country, with direct link and date checked.',
        'Départements, sociétés, centres de recherche, collectifs et réseaux : leurs sites web sont réunis, pays par pays, dans le répertoire numérique du CIAP.': 'Departments, societies, research centres, student groups and networks: their websites are gathered, country by country, in the IACP digital directory.'})
    anglais.HABILLAGE.append((carte_hero(), carte_hero(True)))
    anglais.HABILLAGE.append((carte_obs(), carte_obs(True)))
    for n in anglais.en_pages(): PAGES.append(anglais.traduire(n)[0])
    techniques()
    print(len(PAGES), 'pages')
