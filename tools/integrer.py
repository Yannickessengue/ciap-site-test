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
       "alternateName": ["CIAP", "Inter-African Council for Philosophy"], "url": SITE + "/", "logo": SITE + "/assets/logo-color.png",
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
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="CIAP — Conseil Inter-Africain de Philosophie">\n'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">\n'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/assets/og-ciap.jpg"><meta property="og:locale" content="fr_FR">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            + ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in lds) +
            '<link rel="stylesheet" href="assets/ciap-plus.css">\n')

def finir(s, name, title=None, desc=None, ld=None, noindex=False):
    t = title or re.search(r'<title>(.*?)</title>', s).group(1)
    d = desc or (re.search(r'<meta name="description" content="(.*?)">', s) or [None, ''])[1]
    if title: s = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', s)
    if desc: s = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{esc(desc)}">', s)
    s = s.replace('<link rel="stylesheet" href="assets/style.css">', '<link rel="stylesheet" href="assets/style.css">\n' + seo(name, html.unescape(t), html.unescape(d), ld, noindex))
    s = re.sub(r'<ul class="menu" id="menu">.*?</ul>', lambda m: menu(name), s, count=1, flags=re.S)
    s = re.sub(r'<svg class="afmap foot".*?</svg>', '<img class="afmap foot" src="assets/carte-pied.svg" alt="Carte de l’Afrique : le réseau du CIAP" width="600" height="640" loading="lazy">', s, flags=re.S)
    s = re.sub(r'(Suivre le CIAP sur Facebook</a>)(</div></div>)', lambda m: m.group(1) + f'<a class="fmbr" href="espace-membres.html">{LOCK}<span>Espace membres</span></a>' + m.group(2), s, count=1)
    s = s.replace('<span><a href="mentions-legales.html">Mentions légales</a>', '<span><a href="espace-membres.html">Espace membres</a> · <a href="mentions-legales.html">Mentions légales</a>', 1)
    s = s.replace('<section class="phero">', f'<section class="phero"><div class="ph-af" aria-hidden="true">{SILH}</div>', 1)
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
NOUVELLES_PRETES = False   # passer à True quand le formulaire Infomaniak est branché
LISTE_URL = 'https://groups.google.com/g/african-philosophy-diffusion'   # adresse provisoire, à remplacer par celle de la liste
LISTE_PRETE = False   # passer à True quand la liste existe à LISTE_URL
LISTE_BTN = (f'<a class="btn red" href="{LISTE_URL}" target="_blank" rel="noopener">Rejoindre la liste African Philosophy Diffusion ' + ARROW + '</a>') if LISTE_PRETE else \
    (f'<a class="btn red" href="mailto:{MAIL}?subject=Inscription%20%C3%A0%20African%20Philosophy%20Diffusion">Demander mon inscription à la liste ' + ARROW + '</a>'
     f'<span class="note" style="display:block;margin-top:8px">Ouverture de la liste en cours. En attendant, écrivez à {MAIL}.</span>')

DIF_FORM_ACTIF = '''<form class="dif-f" data-dif>
  <label class="sr" for="{id}">Adresse électronique</label>
  <input id="{id}" type="email" required placeholder="votre@courriel" autocomplete="email">
  <button class="btn dark" type="submit">S’abonner</button>
  <p class="cons fine">Gratuit. Désinscription en un clic ; adresse jamais cédée.</p>
  <p class="dif-ok" role="status" hidden>Les inscriptions ouvriront dès que l’outil d’envoi sera branché. Vous recevrez alors un courriel de confirmation.</p>
</form>'''
DIF_FORM_ATTENTE = '<p class="nouv-att" data-id="{id}">Abonnement bientôt ouvert. Pour être prévenu·e, écrivez à <a href="mailto:contact@ciapphilo.org?subject=Nouvelles%20du%20CIAP">contact@ciapphilo.org</a>.</p>'
DIF_FORM = DIF_FORM_ACTIF if NOUVELLES_PRETES else DIF_FORM_ATTENTE

def carte_obs():
    svg = (R / 'assets/carte-reseau.svg').read_text(encoding='utf-8')
    svg = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    col = {}
    for x in INST:
        for p in re.split(r'\s*·\s*', x['pays']):
            v = 'fisp' if x['affiliation_fisp'] in ('membre_declare', 'membre_verifie') and x['type'] == 'societe_nationale' else 'encours'
            col[p] = 'fisp' if 'fisp' in (col.get(p), v) else v
    def rep(m):
        t = m.group(0); n = re.search(r'data-c="([^"]+)"', t)
        k = col.get(n.group(1)) if n else None
        t = re.sub(r'class="[^"]*"', f'class="c {k or "nd"}"', t)
        return t.replace('<path', f'<path tabindex="0" aria-label="{n.group(1)}"', 1) if n else t
    svg = re.sub(r'<path[^>]*>', rep, svg)
    return svg.replace('<svg ', '<svg class="obs-map" role="img" aria-label="Carte : présence des sociétés de philosophie selon les données disponibles" ', 1)

LEGENDE = '''<ul class="leg">
 <li><i class="k fisp"></i>Société nationale affiliée à la FISP <small>(déclarée, à vérifier)</small></li>
 <li><i class="k encours"></i>Société identifiée, démarches ou contacts en cours</li>
 <li><i class="k nd"></i>Aucune société identifiée dans les données disponibles</li>
</ul>
<p class="leg-n">Le gris signale une lacune de nos données, jamais une absence de philosophie ou d’activité scientifique. L’affiliation au CIAP est indiquée séparément, fiche par fiche.</p>'''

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
      <div class="hs-af" aria-hidden="true">{SILH}</div>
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
    <div><div class="eyebrow">African Philosophy Diffusion</div><h2 id="dif-h">Donner de la visibilité <em>à la philosophie africaine</em></h2>
      <p>La liste de diffusion des annonces scientifiques : colloques, appels à contributions, bourses, soutenances et publications, vérifiés par le CIAP et envoyés directement dans votre messagerie.</p>
      <div class="cta2" style="margin:22px 0 0">{LISTE_BTN}</div></div>
    <div class="nouv"><h3><i>Nouvelles du CIAP</i></h3><p>La lettre d’information du Conseil.</p>{DIF_FORM.format(id="em-acc")}<a class="lk" href="diffusion.html#proposer">Proposer une annonce →</a></div>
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
def agenda():
    rows = ''.join(ev_row(e) for e in sort_ev(EVTS))
    filt = '<button class="on" data-t="all">Tout</button>' + ''.join(f'<button data-t="{t}">{TYPES[t]}</button>' for t in sorted({e["type"] for e in EVTS}))
    main = phero('Actualités', 'Agenda <em>scientifique</em>', 'Colloques, congrès, séminaires, journées d’étude, soutenances, appels à contributions, bourses et mobilités : la philosophie africaine d’abord, sans exclure les initiatives interdisciplinaires pertinentes.', 'Agenda') + f'''
<section>
  <div class="wrap">
    <div class="filters" id="evf" role="group" aria-label="Filtrer par type">{filt}</div>
    <ul class="evs" id="evl">{rows}</ul>
    <div class="propose"><div><h3>Annoncer un événement</h3><p>Une seule validation par le CIAP publie l’annonce dans l’agenda et sur la liste African Philosophy Diffusion.</p></div>
      <a class="btn red" href="diffusion.html#proposer">Proposer une annonce</a></div>
  </div>
</section>'''
    nouvelle('agenda.html', 'Agenda scientifique — CIAP', 'Agenda des colloques, congrès, séminaires, appels à contributions et bourses de la philosophie africaine, sur le continent, dans les Caraïbes et les diasporas.', main)
    for e in EVTS:
        lieu = ', '.join(x for x in [e.get('lieu'), e.get('pays')] if x) or 'À préciser'
        ics = None
        if e.get('date_debut'):
            fin = datetime.date.fromisoformat(e.get('date_fin') or e['date_debut']) + datetime.timedelta(days=1)
            ics = '\r\n'.join(['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//CIAP//Agenda//FR', 'BEGIN:VEVENT', f'UID:{e["id"]}@ciapphilo.org', f'DTSTAMP:{TODAY.replace("-", "")}T000000Z',
                f'DTSTART;VALUE=DATE:{e["date_debut"].replace("-", "")}', f'DTEND;VALUE=DATE:{fin.isoformat().replace("-", "")}', f'SUMMARY:{e["titre"]}', f'LOCATION:{lieu}',
                f'URL:{SITE}/evenements/{e["id"]}.html', 'END:VEVENT', 'END:VCALENDAR', ''])
            (R / 'evenements').mkdir(exist_ok=True); (R / f'evenements/{e["id"]}.ics').write_text(ics, encoding='utf-8')
        src = ''.join(f'<li><a href="{esc(x["url"])}">{esc(x.get("libelle") or x["url"])}</a></li>' for x in e['sources'])
        acts = (f'<a class="btn red" href="{esc(e["lien_inscription"])}" target="_blank" rel="noopener">S’inscrire</a>' if e.get('lien_inscription') else '') + \
               (f'<a class="btn dark" href="evenements/{e["id"]}.ics" download>Ajouter à mon agenda</a>' if ics else '')
        ld = {"@context": "https://schema.org", "@type": "Event", "name": e['titre'], "description": e['presentation'], "location": {"@type": "Place", "name": lieu},
              "organizer": {"@type": "Organization", "name": e['organisateur']},
              "eventStatus": "https://schema.org/" + {"annule": "EventCancelled", "reporte": "EventPostponed"}.get(e['statut_evenement'], "EventScheduled")}
        if e.get('date_debut'): ld['startDate'] = e['date_debut']
        if e.get('date_fin'): ld['endDate'] = e['date_fin']
        main = phero(f'{TYPES.get(e["type"])} · {STATUT[e["statut_evenement"]][0]}', ital(esc(e['titre'])), ital(esc(e['presentation'])), '<a href="agenda.html">Agenda</a>') + f'''
<section>
  <div class="wrap evp">
    <dl class="fiche"><dt>Dates</dt><dd>{esc(fperiode(e))}</dd><dt>Lieu</dt><dd>{esc(lieu)}</dd><dt>Organisateur</dt><dd>{ital(esc(e["organisateur"]))}</dd>
      <dt>Langues</dt><dd>{esc(", ".join(e.get("langues") or []) or "À préciser")}</dd><dt>Échéance</dt><dd>{fdate(e["echeance"]) if e.get("echeance") else "—"}</dd>
      <dt>Statut</dt><dd>{STATUT[e["statut_evenement"]][0]}</dd><dt>Vérifié le</dt><dd>{fdate(e["date_verification"])}</dd></dl>
    <div><div class="cta2">{acts}</div><h3>Source originale</h3><ul class="src">{src}</ul>
      <p class="more"><a class="lk" href="agenda.html">← Tout l’agenda</a> <a class="lk" href="mailto:{MAIL}?subject=Agenda%20%E2%80%94%20correction">Signaler une erreur →</a></p></div>
  </div>
</section>'''
        nouvelle(f'evenements/{e["id"]}.html', f'{e["titre"]} — Agenda du CIAP', f'{e["titre"]} · {fperiode(e)} · {lieu}. {e["presentation"]}'[:300], main, ld=ld, depth=1)

def diffusion():
    opts = ''.join(f'<option value="{k}">{v}</option>' for k, v in TYPES.items())
    main = phero('African Philosophy Diffusion', 'Donner de la visibilité <em>à la philosophie africaine</em>', 'La liste de diffusion gratuite du CIAP : chaque annonce validée — colloque, appel, bourse, soutenance, parution — arrive directement dans votre messagerie, sur le continent comme dans les diasporas.', 'African Philosophy Diffusion') + f'''
<section>
  <div class="wrap two">
    <div><h2>Rejoindre la liste</h2><p class="lead">Gratuite, ouverte à toutes et à tous, indépendante de l’adhésion au CIAP : chaque annonce validée arrive directement dans votre messagerie. L’inscription et la désinscription se font sur la page de la liste.</p>
      <div class="cta2">{LISTE_BTN}</div>
      <div class="nouv box"><h3>Et les <i>Nouvelles du CIAP</i></h3><p>La lettre d’information du Conseil : vie du CIAP, revue <i>Conséquence</i>, rendez-vous.</p>{DIF_FORM.format(id="em-dif")}</div></div>
    <div><h2>Ce que vous recevrez</h2><ul class="tick"><li>Colloques, congrès, séminaires, journées d’étude</li><li>Appels à contributions</li><li>Bourses, financements et mobilités</li><li>Soutenances, écoles scientifiques, ateliers</li><li>Parutions des communautés philosophiques</li></ul>
      <p>Toutes les aires : Afrique, Maghreb, Madagascar et océan Indien, Caraïbes et Haïti, Brésil et Amérique latine, diasporas, Suds globaux.</p></div>
  </div>
</section>
<section id="proposer" style="background:var(--paper)">
  <div class="wrap two">
    <div><h2>Proposer une annonce</h2><p class="lead">Institutions, chercheurs et correspondants peuvent soumettre une annonce. Le CIAP la vérifie, la dédoublonne et la valide avant de la publier dans l’agenda et de la diffuser sur la liste.</p>
      <p class="note">Annonce reçue par WhatsApp ou Telegram : transmettez-la avec son lien d’origine. Les affiches ne sont reproduites qu’avec autorisation.</p></div>
    <form class="pf" id="pf">
      <label>Titre de l’annonce *<input name="titre" required></label>
      <label>Type *<select name="type" required>{opts}</select></label>
      <label>Organisateur *<input name="organisateur" required></label>
      <div class="r2"><label>Date de début<input type="date" name="debut"></label><label>Date de fin<input type="date" name="fin"></label></div>
      <div class="r2"><label>Lieu<input name="lieu"></label><label>Pays<input name="pays"></label></div>
      <label>Échéance éventuelle<input type="date" name="echeance"></label>
      <label>Lien source *<input type="url" name="source" required placeholder="https://"></label>
      <label>Présentation *<textarea name="presentation" rows="5" required></textarea></label>
      <label>Votre courriel *<input type="email" name="courriel" required></label>
      <label class="cons"><input type="checkbox" required> <span>Ces informations sont publiques ; l’affiche jointe, s’il y en a une, peut être reproduite.</span></label>
      <button class="btn red" type="submit">Envoyer l’annonce</button>
      <p class="note">L’envoi prépare un courriel structuré vers {MAIL}.</p>
    </form>
  </div>
</section>'''
    nouvelle('diffusion.html', 'African Philosophy Diffusion — la liste de diffusion de la philosophie africaine', 'Rejoignez African Philosophy Diffusion, la liste de diffusion gratuite qui donne de la visibilité à la philosophie africaine, abonnez-vous aux Nouvelles du CIAP ou proposez une annonce.', main)

def observatoire():
    REG = {'ouest': 'Afrique de l’Ouest', 'centre': 'Afrique centrale', 'est': 'Afrique de l’Est', 'australe': 'Afrique australe', 'nord': 'Afrique du Nord et Maghreb', 'pan': 'Réseaux panafricains, internationaux et diasporiques'}
    FISP = {'inconnu': 'Non renseignée', 'membre_declare': 'Membre (déclaré, à vérifier)', 'membre_verifie': 'Membre (vérifié)', 'non_membre': 'Non membre'}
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
        if p.name == 'congres.html' and 'id="ethiopie-2032"' not in s:
            s = s.replace('<section class="eth-sec">', '<section class="eth-sec" id="ethiopie-2032">', 1)
        finir(s, p.name, ld=ld, noindex=(p.name == 'espace-membres.html'))

def techniques():
    excl = {'espace-membres.html'}
    urls = ''.join(f'<url><loc>{SITE}/{p[:-10] if p.endswith("index.html") else p}</loc><lastmod>{TODAY}</lastmod></url>\n' for p in PAGES if p not in excl)
    (R / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding='utf-8')
    (R / 'robots.txt').write_text(f'User-agent: *\nDisallow: /espace-membres.html\nDisallow: /src/\nDisallow: /tools/\nDisallow: /imports/\nDisallow: /lettres/\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')

if __name__ == '__main__':
    accueil(); anciennes(); agenda(); diffusion(); observatoire(); hountondji(); publications.pages(nouvelle, phero)
    import anglais
    for n in anglais.EN: PAGES.append(anglais.traduire(n)[0])
    techniques()
    print(len(PAGES), 'pages')
