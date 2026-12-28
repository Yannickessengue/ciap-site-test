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
import publications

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
 ('Le CIAP', 'le-ciap.html', [('Histoire &amp; gouvernance', 'le-ciap.html'), ('Statuts', 'statuts.html'), ('Documents', 'documents.html'), ('Partenaires', 'partenaires.html')]),
 ('Actualités', 'actualites.html', [('Actualités', 'actualites.html'), ('Agenda scientifique', 'agenda.html'), ('African Philosophy Diffusion', 'diffusion.html'), ('Médias', 'medias.html')]),
 ('Observatoire', 'observatoire.html', [('Carte et répertoire', 'observatoire.html'), ('Sociétés membres', 'societes.html'), ('Enregistrer sa société', 'societes.html#enregistrer')]),
 ('Tokyo 2028', 'tokyo-2028.html', [('Cap sur Tokyo 2028', 'tokyo-2028.html'), ('Congrès &amp; rencontres', 'congres.html'), ('Biennale de philosophie (BIPSEFA)', 'biennale.html'), ('Éthiopie 2032', 'congres.html#ethiopie-2032')]),
 ('Publications', 'publications.html', [('Revue <i>Conséquence</i>', 'revue.html'), ('Publications &amp; recherches', 'publications.html'), ('Manuel interafricain', 'manuel-interafricain.html'), ('Proposer un projet de recherche', 'publications.html#projets'), ('Enseignement', 'enseignement.html')]),
 ('Mémoire', 'espace-hountondji.html', [('Espace Hountondji', 'espace-hountondji.html'), ('Hommage à Tanella Boni', 'index.html#hommage'), ('Cotonou 2025 en images', 'medias.html#gal')]),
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
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">\n'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/assets/og-ciap.jpg"><meta property="og:locale" content="fr_FR">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            + ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in lds) +
            '<link rel="stylesheet" href="assets/ciap-plus.css">\n')

NOM_FR, NOM_EN = 'Conseil Inter-Africain de Philosophie', 'Inter-African Council for Philosophy'
def titre_bilingue(t, name):
    if name == 'index.html': return f'CIAP/IACP — {NOM_FR} | {NOM_EN}'
    if 'IACP' in t: return t
    t = re.sub(r'\s+[—|·-]\s+(?:Agenda du )?CIAP$', '', t)
    if re.search(r'\bCIAP\b', t): return re.sub(r'\bCIAP\b', 'CIAP/IACP', t, count=1)
    return t + ' — CIAP/IACP'

def finir(s, name, title=None, desc=None, ld=None, noindex=False):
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
    s = s.replace('<section class="phero">', f'<section class="phero"><div class="ph-af" aria-hidden="true">{SILH}</div>', 1)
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

def nouvelle(name, title, desc, main, ld=None, depth=0):
    s = re.sub(r'<main id="top">.*</main>', lambda m: f'<main id="top">\n{main}\n</main>', TEMPLATE, count=1, flags=re.S)
    s = re.sub(r'<a href="[^"]+" class="on">', '<a href="#">', s)
    if depth: s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../">', 1)
    finir(s, name, title, desc, ld)

def phero(eyebrow, h1, lead, crumb):
    return (f'<section class="phero">\n  <div class="wrap">\n    <div class="eyebrow">{eyebrow}</div>\n    <h1>{h1}</h1>\n'
            f'    <p class="lead">{lead}</p>\n    <div class="crumbs"><a href="index.html">Accueil</a> · {crumb}</div>\n  </div>\n</section>')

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
  <div class="inf-success" style="display:none"><p class="nouv-ok">{L("Inscription enregistrée. Un courriel de confirmation vous a été envoyé : vérifiez votre boîte de réception.", "Subscription recorded. A confirmation email has been sent to you: please check your inbox.")}</p><p><a href="#" class="inf-btn lk">{L("← Retour", "← Back")}</a></p></div>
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

def carte_obs():
    svg = (R / 'assets/carte-reseau.svg').read_text(encoding='utf-8')
    svg = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    col = {}
    for x in INST:
        for p in re.split(r'\s*·\s*', x['pays']):
            v = 'fisp' if x['affiliation_fisp'] == 'membre_verifie' else 'encours'
            col[p] = 'fisp' if 'fisp' in (col.get(p), v) else v
    def rep(m):
        t = m.group(0); n = re.search(r'data-c="([^"]+)"', t)
        k = col.get(n.group(1)) if n else None
        t = re.sub(r'class="[^"]*"', f'class="c {k or "nd"}"', t)
        return t.replace('<path', f'<path tabindex="0" aria-label="{n.group(1)}"', 1) if n else t
    svg = re.sub(r'<path[^>]*>', rep, svg)
    return svg.replace('<svg ', '<svg class="obs-map" role="img" aria-label="Carte : présence des sociétés de philosophie selon les données disponibles" ', 1)

LEGENDE = '''<ul class="leg">
 <li><i class="k fisp"></i>Société affiliée à la FISP <small>(répertoire officiel de la FISP, vérifié le 28 décembre 2026)</small></li>
 <li><i class="k encours"></i>Société identifiée, démarches ou contacts en cours</li>
 <li><i class="k nd"></i>Aucune société identifiée dans les données disponibles</li>
</ul>
<p class="leg-n">Le gris signale une lacune de nos données, jamais une absence de philosophie ou d’activité scientifique. L’affiliation au CIAP est indiquée séparément, fiche par fiche.</p>'''

# ------------------------------------------------------------------ carte de l'accueil (2e diapositive)
# Même carte que l'annuaire et l'Observatoire (frontières, Madagascar), colorée d'après data/institutions.json :
# rouge = société nationale figurant au répertoire officiel de la FISP (vérifié) ; jaune = société ou institution identifiée.
# Aucune affiliation n'est inventée : un pays sans fiche reste neutre.
def pays_inst():
    m = {}
    for x in INST:
        for p in re.split(r'\s*·\s*', x['pays']): m.setdefault(p, []).append(x)
    return m

def carte_hero(en=False):
    svg = (R / 'assets/carte-reseau.svg').read_text(encoding='utf-8')
    svg = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    mp = pays_inst(); k = [0]
    def rep(m):
        t = m.group(0); n = re.search(r'data-c="([^"]+)"', t)
        xs = mp.get(n.group(1)) if n else None
        if not xs: return re.sub(r'class="[^"]*"', 'class="c nd"', t)
        fisp = any(x['affiliation_fisp'] == 'membre_verifie' for x in xs)
        k[0] += 1
        noms = ' | '.join(x['nom'] + (' — FISP' if x['affiliation_fisp'] == 'membre_verifie' else '') for x in xs)
        t = re.sub(r'class="[^"]*"', f'class="c {"fisp" if fisp else "encours"}" style="--i:{k[0]}"', t)
        return t.replace('<path', f'<path tabindex="0" role="button" data-tip="{esc(noms)}" aria-label="{esc(pays(n.group(1), en))} : {esc(noms)}"', 1)
    svg = re.sub(r'<path[^>]*>', rep, svg)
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
    svg = re.sub(r'<svg [^>]*viewBox="[^"]*"', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-120 -45 830 715" class="hm-svg" role="img" aria-label="{lab("Carte : sociétés de philosophie identifiées en Afrique ; passer sur un pays pour voir la société", "Map: philosophy societies identified in Africa; hover over a country to see the society")}"', svg, count=1)
    leg = (f'<ul class="hm-leg"><li><i class="k fisp"></i>{lab("Société affiliée à la FISP (répertoire officiel)", "Society affiliated to FISP (official directory)")}</li>'
           f'<li><i class="k encours"></i>{lab("Société ou institution identifiée", "Society or institution identified")}</li>'
           f'<li><i class="k nd"></i>{lab("Pas encore de donnée", "No data yet")}</li></ul>')
    return (f'<div class="hm" data-href="observatoire.html">{svg}<div class="hm-tip" role="status" aria-live="polite" hidden></div>{leg}'
            f'<a class="hm-more lk" href="observatoire.html">{lab("Explorer l’Observatoire →", "Explore the Observatory →")}</a></div>')

# ------------------------------------------------------------------ accueil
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
    ajout = f'''
<section class="difband" id="diffusion" aria-labelledby="dif-h">
  <div class="wrap difband-in">
    <div><div class="eyebrow">African Philosophy Diffusion</div><h2 id="dif-h">Diffusion scientifique <em>en philosophie africaine</em></h2>
      <p>La liste d’annonces du CIAP, modérée avant chaque envoi : appels à contributions, colloques, séminaires, publications et bourses, en français et en anglais, directement dans votre messagerie.</p>
      <div class="cta2" style="margin:22px 0 0">{LISTE_BTN}</div></div>
    <div class="nouv"><h3><i>Nouvelles du CIAP</i></h3><p>La lettre d’information du Conseil.</p>{DIF_FORM("em-acc")}<a class="lk" href="diffusion.html">Tout sur la liste →</a></div>
  </div>
</section>
<section class="evobs" aria-labelledby="ev-h">
  <div class="wrap evobs-in">
    <div><div class="eyebrow">Agenda scientifique</div><h2 id="ev-h">Prochains <em>rendez-vous</em></h2>
      <ul class="evs">{evs}</ul>
      <p class="more"><a class="lk" href="agenda.html">Tout l’agenda →</a> <a class="lk" href="diffusion.html#proposer">Annoncer un événement →</a></p></div>
    <a class="obs-card" href="observatoire.html"><div class="eyebrow">Observatoire</div><h3>La carte des sociétés de philosophie</h3>
      {carte_obs()}<span class="lk">Explorer la carte et le répertoire →</span></a>
  </div>
</section>'''
    s = s.replace(hero, new_hero + ajout, 1)
    s = re.sub(r'<div class="une">.*?</div>\s*</div>\s*</section>', lambda m: publications.UNE + '\n  </div>\n</section>', s, count=1, flags=re.S)
    s = s.replace('<section class="eth-sec">', '<section class="eth-sec" id="ethiopie-2032">', 1)
    finir(s, 'index.html')

# ------------------------------------------------------------------ nouvelles pages
# ------------------------------------------------------------------ agenda scientifique (FR et EN à égalité)
from commun import TYPES_EN, MODAL, MODAL_EN, LANGUES, DISCIPLINES, pays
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
    ech = (f'<span class="ev-e">{"Deadline" if en else "Échéance"} : {fdate(e["echeance"], en)}</span>' if e.get('echeance') else '')
    meta = ' · '.join(x for x in [lieu_de(e, en), typ(e['type'], en), (MODAL_EN if en else MODAL).get(e.get('modalite'))] if x)
    attrs = (f'data-d="{e.get("date_debut") or ""}" data-f="{e.get("date_fin") or e.get("date_debut") or ""}" data-p="{esc(e.get("pays") or "")}" '
             f'data-l="{" ".join(e.get("langues") or [])}" data-di="{" ".join(e.get("disciplines") or [])}" data-t="{e["type"]}" data-m="{e.get("modalite") or ""}"')
    return (f'<li {attrs}><a href="evenements/{e["id"]}.html"><span class="ev-d">{esc(fperiode(e, en))}</span>'
            f'<span class="ev-t"><b lang="{(e.get("langues") or ["fr"])[0] if (e.get("langues") or ["fr"])[0] in ("fr", "en", "pt", "ar", "es") else "fr"}">{ital(esc(e["titre_original"]))}</b>'
            f'<span class="ev-r">{ital(esc(res))}</span><small>{esc(meta)}</small>{ech}</span>'
            f'<span class="ev-s s-{e["statut_evenement"]}">{st}</span></a></li>')

def filtres(en):
    def sel(nom, label, opts):
        o = ''.join(f'<option value="{esc(v)}">{esc(t)}</option>' for v, t in opts)
        return f'<label>{label}<select data-f="{nom}"><option value="">{"All" if en else "Tous"}</option>{o}</select></label>'
    per = [('avenir', 'Upcoming' if en else 'À venir'), ('30', 'Next 30 days' if en else '30 prochains jours'), ('90', 'Next 3 months' if en else '3 prochains mois'),
           ('365', 'Next 12 months' if en else '12 prochains mois'), ('passe', 'Past' if en else 'Passés'), ('tout', 'All dates' if en else 'Toutes les dates')]
    o_per = ''.join(f'<option value="{v}"{" selected" if v == "avenir" else ""}>{t}</option>' for v, t in per)
    ps = sorted({e['pays'] for e in EVTS if e.get('pays')}, key=lambda p: pays(p, en))
    ls = [k for k in LANGUES if any(k in (e.get('langues') or []) for e in EVTS)]
    ds = [k for k in DISCIPLINES if any(k in (e.get('disciplines') or []) for e in EVTS)]
    ts = sorted({e['type'] for e in EVTS}, key=lambda t: typ(t, en))
    ms = [k for k in ('presentiel', 'en_ligne', 'mixte') if any(e.get('modalite') == k for e in EVTS)]
    return (f'<form class="agf" id="agf" aria-label="{"Filter the calendar" if en else "Filtrer l’agenda"}">'
            f'<label>{"Dates" if en else "Période"}<select data-f="per">{o_per}</select></label>'
            + sel('p', 'Country' if en else 'Pays', [(p, pays(p, en)) for p in ps])
            + sel('l', 'Language' if en else 'Langue', [(k, lab(LANGUES, k, en)) for k in ls])
            + sel('di', 'Discipline', [(k, lab(DISCIPLINES, k, en)) for k in ds])
            + sel('t', 'Type of event' if en else 'Type d’événement', [(t, typ(t, en)) for t in ts])
            + sel('m', 'Format' if en else 'Modalité', [(k, (MODAL_EN if en else MODAL)[k]) for k in ms])
            + f'<button type="reset" class="lk">{"Reset" if en else "Réinitialiser"}</button></form>'
            f'<p class="agn" id="agn" aria-live="polite" data-un="{"announcement" if en else "annonce"}" data-pl="{"announcements" if en else "annonces"}"></p>'
            f'<p class="agv" id="agv" hidden>{"No announcement matches these filters." if en else "Aucune annonce ne correspond à ces filtres."}</p>')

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
        nouvelle(name, f'{e["titre_original"]} — Agenda du CIAP', f'{e["titre_original"]} · {fperiode(e)} · {lieu}. {e.get("resume_fr") or ""}'[:300], fiche_main(e, False), ld=ld, depth=1)
        EN_MAIN[name] = {'main': en_main(fiche_main(e, True)), '_title': f'{e["titre_original"]} — IACP calendar', '_desc': f'{e["titre_original"]} · {fperiode(e, True)} · {lieu_de(e, True)}. {e.get("resume_en") or ""}'[:300]}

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
<section style="background:var(--paper)">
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

def anciennes():
    for p in sorted(ORIG.glob('*.html')):
        if p.name == 'index.html': continue
        s = p.read_text(encoding='utf-8')
        ld = None
        if p.name == 'revue.html':
            ld = {"@context": "https://schema.org", "@type": "Periodical", "name": "Conséquence", "url": SITE + "/revue.html", "inLanguage": ["fr", "en"], "publisher": {"@id": SITE + "/#ciap"}}
        if p.name == 'actualites.html': s = publications.actualites_html(s)
        if p.name == 'espace-membres.html':
            s = re.sub(r'<h3>Connexion</h3>.*?<p class="note">L’espace membres ouvrira prochainement\. En attendant, écrivez à contact@ciapphilo\.org\.</p>',
                       '<h3>Ouverture prochaine</h3><p>L’espace membres ouvrira après l’Assemblée générale, une fois les statuts adoptés et les cotisations fixées par le bureau. Aucune connexion n’est possible pour le moment.</p>'
                       '<p>Pour toute demande d’adhésion ou de document : <a href="mailto:contact@ciapphilo.org">contact@ciapphilo.org</a>.</p>', s, count=1, flags=re.S)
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
    urls = ''.join(f'<url><loc>{SITE}/{p[:-10] if p.endswith("index.html") else p}</loc><lastmod>{TODAY}</lastmod></url>\n' for p in PAGES if p not in excl)
    (R / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding='utf-8')
    (R / 'robots.txt').write_text(f'User-agent: *\nDisallow: /espace-membres.html\nDisallow: /src/\nDisallow: /tools/\nDisallow: /imports/\nDisallow: /lettres/\nDisallow: /test-nouvelles.html\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')

if __name__ == '__main__':
    accueil(); anciennes(); agenda(); diffusion(); observatoire(); hountondji(); publications.pages(nouvelle, phero)
    import anglais
    anglais.EXTRA.update(EN_MAIN)
    anglais.HABILLAGE.append((carte_hero(), carte_hero(True)))
    for n in anglais.en_pages(): PAGES.append(anglais.traduire(n)[0])
    techniques()
    print(len(PAGES), 'pages')
