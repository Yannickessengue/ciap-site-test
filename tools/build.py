"""Construction du site du CIAP (refonte PR 01).

python3 tools/build.py            -> régénère toutes les pages à la racine du dépôt
Sources : src/pages/*.html (contenus existants), src/fragments/, data/*.json, textes ci-dessous.
Le site reste statique (GitHub Pages) : aucune base de données à administrer en phase 1.
"""
import json, re, html, pathlib, datetime, unicodedata

R = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://ciapphilo.org'
FB = 'https://www.facebook.com/profile.php?id=61586312145628'
MAIL = 'contact@ciapphilo.org'
TODAY = datetime.date.today().isoformat()

def load(p): return json.loads((R / p).read_text(encoding='utf-8'))
INST = [x for x in load('data/institutions.json')['institutions'] if x['statut_publication'] == 'publie']
EVTS = [x for x in load('data/evenements.json')['evenements'] if x['statut_publication'] == 'publie']
ACTS = load('data/actualites.json')['actualites']
SILH = (R / 'assets/afrique-silhouette.svg').read_text(encoding='utf-8')
FRAG = {p.stem: p.read_text(encoding='utf-8') for p in (R / 'src/fragments').glob('*.html')}

def esc(s): return html.escape(s or '', quote=True)
REVUES = ['Conséquence', 'Thought and Practice', 'South African Journal of Philosophy']
def ital(s):
    for r in REVUES: s = re.sub(r'(?<![>\w])' + re.escape(r) + r'(?![\w<])', f'<i>{r}</i>', s)
    return s
def strip(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<[^>]+>', ' ', s, flags=re.S))).strip()

MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def fdate(d, en=False):
    y, m, j = d.split('-')
    return f'{MONTHS[int(m)-1]} {int(j)}, {y}' if en else f'{int(j)}{"er" if j == "01" else ""} {MOIS[int(m)-1]} {y}'
def fperiode(e, en=False):
    if not e.get('date_debut'): return e.get('date_texte') or ('Date to be set' if en else 'Date à fixer')
    a, b = e['date_debut'], e.get('date_fin')
    if not b or a == b: return fdate(a, en)
    if a[:7] == b[:7]:
        return (f'{MONTHS[int(a[5:7])-1]} {int(a[8:])}–{int(b[8:])}, {a[:4]}' if en else f'{int(a[8:])}–{int(b[8:])} {MOIS[int(a[5:7])-1]} {a[:4]}')
    return f'{fdate(a, en)} – {fdate(b, en)}'

STATUT = {'confirme': ('Confirmé', 'Confirmed'), 'en_preparation': ('En préparation', 'In preparation'),
          'programme_a_venir': ('Programme à venir', 'Programme to come'), 'date_a_fixer': ('Date à fixer', 'Date to be set'),
          'a_annoncer': ('À annoncer', 'To be announced'), 'reporte': ('Reporté', 'Postponed'), 'annule': ('Annulé', 'Cancelled')}
TYPES = {'congres': 'Congrès', 'colloque': 'Colloque', 'conference': 'Conférence', 'seminaire': 'Séminaire', 'journee_etude': 'Journée d’étude',
         'soutenance': 'Soutenance', 'atelier': 'Atelier', 'ecole': 'École scientifique', 'appel': 'Appel à contributions', 'bourse': 'Bourse',
         'mobilite': 'Mobilité', 'vie_du_conseil': 'Vie du Conseil', 'autre': 'Événement'}
MODAL = {'presentiel': 'Sur place', 'en_ligne': 'En ligne', 'mixte': 'Sur place et en ligne', None: 'À préciser'}

# ------------------------------------------------------------------ navigation
NAV = [
 ('Le Conseil', 'le-ciap.html', [('Présentation et histoire', 'le-ciap.html'), ('Statuts', 'statuts.html'), ('Sociétés affiliées', 'societes.html'),
     ('Adhérer', 'adherer.html'), ('Partenaires', 'partenaires.html'), ('Documents', 'documents.html')]),
 ('Observatoire', 'observatoire.html', [('Cartographie', 'observatoire.html#carte'), ('Répertoire des institutions', 'observatoire.html#repertoire'),
     ('Sociétés philosophiques', 'societes.html')]),
 ('Vie philosophique', 'actualites.html', [('Actualités', 'actualites.html'), ('Agenda scientifique', 'agenda.html'), ('African Philosophy Diffusion', 'diffusion.html'),
     ('PALABRE', 'palabre.html'), ('Proposer une annonce', 'diffusion.html#proposer'), ('Médias', 'medias.html')]),
 ('Publications', 'publications.html', [('Revue <i>Conséquence</i>', 'revue.html'), ('Ouvrages et actes', 'publications.html'), ('Enseignement', 'enseignement.html')]),
 ('Mémoire', 'memoire.html', [('Espace Hountondji', 'espace-hountondji.html'), ('Histoire du CIAP', 'le-ciap.html#histoire'),
     ('Archives et photographies', 'memoire.html#archives'), ('Hommage à Tanella Boni', 'memoire.html#hommage')]),
 ('Horizons', 'horizons.html', [('Tokyo 2028', 'tokyo-2028.html'), ('Congrès et rencontres', 'congres.html'), ('Diasporas et Caraïbes', 'horizons.html#diasporas'),
     ('Suds globaux', 'horizons.html#suds'), ('Éthiopie 2032', 'horizons.html#ethiopie-2032')]),
]
NAV_EN = ['The Council', 'Observatory', 'Philosophical life', 'Publications', 'Memory', 'Horizons']
SECTION_OF = {}
for i, (lab, href, subs) in enumerate(NAV):
    for _, h in [(lab, href)] + subs: SECTION_OF.setdefault(h.split('#')[0], i)

ICON_SEARCH = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>'
ICON_FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8h3V4h-3c-2.8 0-5 2.2-5 5v2H7v4h2v9h4v-9h3l1-4h-4V9c0-.6.4-1 1-1z"/></svg>'

def header(cur, b, en=False, alt=None):
    items = []
    for i, (lab, href, subs) in enumerate(NAV):
        on = ' class="on"' if cur == i else ''
        sub = ''.join(f'<li><a href="{b}{h}">{l}</a></li>' for l, h in subs)
        items.append(f'<li class="has"><a href="{b}{href}"{on}>{NAV_EN[i] if en else lab}</a><ul class="sub">{sub}</ul></li>')
    lang_fr = f'<a href="{b}index.html" lang="fr"{" class=on" if not en else ""}>FR</a>'
    lang_en = f'<a href="{b}en/index.html" lang="en"{" class=on" if en else ""}>EN</a>'
    return f'''<a class="skip" href="#contenu">{"Skip to content" if en else "Aller au contenu"}</a>
<div class="tb"><div class="wrap tb-in">
  <span class="tb-l">{"Inter-African Council for Philosophy — Cotonou, 1973" if en else "Conseil Inter-Africain de Philosophie — Cotonou, 1973"}</span>
  <div class="tb-r">
    <a href="{b}espace-membres.html" class="tb-m">{"Members" if en else "Espace membres"}</a>
    <span class="langs" aria-label="Langue">{lang_fr}<span aria-hidden="true">·</span>{lang_en}</span>
    <label class="auto notranslate" title="Traduction automatique"><span class="sr">Autres langues (traduction automatique)</span><select id="langSel" aria-label="Autres langues (traduction automatique)">
      <option value="fr">{"Other languages" if en else "Autres langues"}</option><option value="pt">Português</option><option value="ar">العربية</option><option value="es">Español</option><option value="sw">Kiswahili</option><option value="de">Deutsch</option><option value="en">English (auto)</option>
    </select></label>
    <a class="tb-fb" href="{FB}" target="_blank" rel="noopener" aria-label="Facebook du CIAP">{ICON_FB}</a>
  </div></div></div>
<header id="hd" class="site-hd"><div class="wrap nav">
  <a class="brand notranslate" href="{b}{"en/" if en else ""}index.html" aria-label="CIAP — {"home" if en else "accueil"}"><img src="{b}assets/logo-color.png" alt="CIAP" width="360" height="255"><span><b>CIAP</b><small>{"Inter-African Council<br>for Philosophy" if en else "Conseil Inter-Africain<br>de Philosophie"}</small></span></a>
  <nav aria-label="{"Main navigation" if en else "Navigation principale"}"><ul class="mn" id="menu">{"".join(items)}
    <li class="m-only"><a href="{b}espace-membres.html">{"Members" if en else "Espace membres"}</a></li></ul></nav>
  <div class="nav-r"><a class="ico" href="{b}recherche.html" aria-label="{"Search" if en else "Rechercher"}">{ICON_SEARCH}</a>
  <button class="bgr" id="bg" aria-label="Menu" aria-expanded="false" aria-controls="menu"><span></span><span></span><span></span></button></div>
</div></header>'''

def footer(b, en=False):
    cols = ''.join(f'<div><h4><a href="{b}{href}">{NAV_EN[i] if en else lab}</a></h4><ul>' + ''.join(f'<li><a href="{b}{h}">{l}</a></li>' for l, h in subs[:4]) + '</ul></div>'
                   for i, (lab, href, subs) in enumerate(NAV))
    return f'''<footer class="site-ft"><div class="wrap">
  <div class="ft-top">
    <div class="ft-id"><img src="{b}assets/logo-white.png" alt="CIAP" width="300" height="214" loading="lazy">
      <div><p class="notranslate">Conseil Inter-Africain de Philosophie<br>Inter-African Council for Philosophy</p>
      <p class="sig">Fédérer · Représenter · Informer · Relier · Préserver</p></div></div>
    <div class="ft-dif"><h4>African Philosophy Diffusion</h4><p>{"Free scientific announcements, by e-mail." if en else "Les annonces scientifiques, gratuitement, par courriel."}</p>
      <a class="btn red" href="{b}diffusion.html">{"Subscribe" if en else "S’inscrire"}</a>
      <p class="ft-c"><a href="mailto:{MAIL}">{MAIL}</a> · <a href="{FB}" target="_blank" rel="noopener">Facebook</a></p></div>
  </div>
  <div class="ft-cols">{cols}</div>
  <div class="ft-bot"><span>© 2026 Conseil Inter-Africain de Philosophie</span><span><a href="{b}mentions-legales.html">Mentions légales</a> · <a href="{b}confidentialite.html">Confidentialité</a> · <a href="{b}plan-du-site.html">Plan du site</a></span></div>
</div></footer>
<div id="gt" hidden></div>'''

ORG_LD = {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "/#ciap", "name": "Conseil Inter-Africain de Philosophie",
          "alternateName": ["CIAP", "Inter-African Council for Philosophy"], "url": SITE + "/", "logo": SITE + "/assets/logo-color.png",
          "foundingDate": "1973-01-03", "foundingLocation": {"@type": "Place", "name": "Cotonou, Bénin"}, "email": MAIL, "sameAs": [FB]}

def page(path, title, desc, body, cur=None, crumbs=None, ld=None, en=False, alt=None, legacy=False, noindex=False, after='', og_type='website'):
    depth = path.count('/')
    b = '../' * depth
    url = SITE + '/' + ('' if path == 'index.html' else path.replace('index.html', ''))
    lds = [ORG_LD] if path in ('index.html', 'en/index.html') else []
    if crumbs:
        lds.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": strip(n), "item": SITE + '/' + h} for i, (n, h) in enumerate([("Accueil", "")] + crumbs)]})
    if ld: lds += ld if isinstance(ld, list) else [ld]
    hreflang = ''
    if alt:
        hreflang = (f'<link rel="alternate" hreflang="fr" href="{SITE}/">\n<link rel="alternate" hreflang="en" href="{SITE}/en/">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{SITE}/">\n')
    crumb_html = ''
    if crumbs and not legacy:
        crumb_html = f'<nav class="crumbs" aria-label="Fil d’Ariane"><a href="{b}index.html">Accueil</a>' + ''.join(
            f' <span aria-hidden="true">/</span> <a href="{b}{h}">{n}</a>' for n, h in crumbs[:-1]) + f' <span aria-hidden="true">/</span> <span>{crumbs[-1][0]}</span></nav>'
    css = f'<link rel="stylesheet" href="{b}assets/style.css">\n' if legacy else ''
    doc = f'''<!DOCTYPE html>
<html lang="{"en" if en else "fr"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{'<meta name="robots" content="noindex, nofollow">' if noindex else ''}
<link rel="canonical" href="{url}">
{hreflang}<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="CIAP — Conseil Inter-Africain de Philosophie">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/assets/og-ciap.jpg"><meta property="og:locale" content="{"en_GB" if en else "fr_FR"}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#626262">
<link rel="icon" href="{b}assets/logo-color.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500&family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Lato:ital,wght@0,300;0,400;0,700;1,400&display=swap" rel="stylesheet">
{css}<link rel="stylesheet" href="{b}assets/ciap.css">
{"".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in lds)}
</head>
<body class="{"legacy" if legacy else "neuf"}">
{header(cur, b, en)}
<main id="contenu">{crumb_html}
{body}
</main>
{after}
{footer(b, en)}
<script src="{b}assets/ciap.js" defer></script>
{f'<script src="{b}assets/site.js" defer></script>' if legacy else ''}
<script src="https://translate.google.com/translate_a/element.js?cb=gtInit" defer></script>
</body>
</html>
'''
    out = R / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(re.sub(r'\n{3,}', '\n\n', doc), encoding='utf-8')
    PAGES.append((path, title, desc, strip(body)))

PAGES = []

# ------------------------------------------------------------------ éléments communs
def hero_inner(eyebrow, h1, lead):
    return f'<section class="ph"><div class="wrap"><p class="eyebrow">{eyebrow}</p><h1>{h1}</h1><p class="lead">{lead}</p></div><div class="ph-af" aria-hidden="true">{SILH}</div></section>'

def ev_row(e, b, en=False):
    st = STATUT.get(e['statut_evenement'], ('', ''))[1 if en else 0]
    lieu = ', '.join(x for x in [e.get('lieu'), e.get('pays')] if x)
    cls = ' annule' if e['statut_evenement'] in ('annule', 'reporte') else ''
    return (f'<li class="ev{cls}"><a href="{b}evenements/{e["id"]}.html"><span class="ev-d">{esc(fperiode(e, en))}</span>'
            f'<span class="ev-t"><b>{ital(esc(e["titre"]))}</b><small>{esc(lieu)} · {esc(TYPES.get(e["type"], ""))}</small></span>'
            f'<span class="ev-s s-{e["statut_evenement"]}">{st}</span></a></li>')

def sort_ev(evs):
    return sorted(evs, key=lambda e: (e.get('date_debut') or (re.findall(r'\d{4}', e.get('date_texte') or '9999') or ['9999'])[0] + '-12-31'))

DIFF_FORM = '''<form class="dif-f" action="#" method="post" data-dif>
  <label class="sr" for="{id}">Adresse électronique</label>
  <input id="{id}" type="email" name="email" required placeholder="{ph}" autocomplete="email">
  <button class="btn red" type="submit">{btn}</button>
  <label class="cons"><input type="checkbox" required name="consentement"> <span>{cons}</span></label>
  <p class="dif-ok" role="status" hidden>{ok}</p>
</form>'''
def dif_form(id_, en=False):
    if en:
        return DIFF_FORM.format(id=id_, ph='your@email', btn='Subscribe', cons='I agree to receive African Philosophy Diffusion announcements. One-click unsubscribe; address never shared.',
                                ok='Preview: subscriptions will open once the list manager is connected. You will receive a confirmation e-mail.')
    return DIFF_FORM.format(id=id_, ph='votre@courriel', btn='S’inscrire', cons='J’accepte de recevoir les annonces de African Philosophy Diffusion. Désinscription en un clic ; adresse jamais cédée.',
                            ok='Préversion : les inscriptions ouvriront dès que le gestionnaire de liste sera branché. Un courriel de confirmation vous sera envoyé.')

# ------------------------------------------------------------------ carte de l'Observatoire
def couleur_pays():
    c = {}
    for x in INST:
        for p in re.split(r'\s*·\s*', x['pays']):
            prev = c.get(p)
            v = 'fisp' if x['affiliation_fisp'] in ('membre_declare', 'membre_verifie') and x['type'] == 'societe_nationale' else 'encours'
            c[p] = 'fisp' if 'fisp' in (prev, v) else v
    return c

def carte(cls='obs-map'):
    svg = (R / 'assets/carte-reseau.svg').read_text(encoding='utf-8')
    col = couleur_pays()
    svg = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    def rep(m):
        tag = m.group(0)
        name = re.search(r'data-c="([^"]+)"', tag)
        k = col.get(name.group(1)) if name else None
        tag = re.sub(r'class="[^"]*"', f'class="c {k or "nd"}"', tag)
        if name: tag = tag.replace('<path', f'<path tabindex="0" aria-label="{name.group(1)}"', 1)
        return tag
    svg = re.sub(r'<path[^>]*>', rep, svg)
    svg = svg.replace('<svg ', f'<svg class="{cls}" role="img" aria-label="Carte de l’Afrique : présence des sociétés de philosophie selon les données disponibles" ', 1)
    return svg

LEGENDE = '''<ul class="leg">
 <li><i class="k fisp"></i>Société nationale affiliée à la FISP <small>(déclarée, à vérifier)</small></li>
 <li><i class="k encours"></i>Société identifiée, démarches ou contacts en cours</li>
 <li><i class="k nd"></i>Aucune société identifiée dans les données disponibles</li>
</ul>
<p class="leg-n">Le gris signale une lacune de nos données, jamais une absence de philosophie ou d’activité scientifique. Les affiliations au CIAP sont indiquées séparément, fiche par fiche.</p>'''

# ------------------------------------------------------------------ ACCUEIL
TXT = {
 'fr': dict(
  eyebrow='Conseil Inter-Africain de Philosophie · depuis 1973',
  h1='L’Afrique des philosophies', sig='Fédérer. Représenter. Relier.',
  lead='Le CIAP se donne pour projet de fédérer les sociétés et communautés philosophiques d’Afrique, des Caraïbes et des diasporas, de les représenter auprès des instances internationales et de relier les personnes, les institutions et les espaces intellectuels.',
  b1='Recevoir les annonces', b2='Découvrir le Conseil',
  dif_t='African Philosophy Diffusion', dif_h='Donner de la visibilité à la philosophie africaine : les annonces, validées par le CIAP, dans votre boîte aux lettres.',
  dif_p='Colloques, appels à contributions, bourses, soutenances : une liste de diffusion gratuite, ouverte à toutes et à tous, indépendante de l’adhésion au CIAP.',
  dif_l='Proposer une annonce',
  act_e='Vie du Conseil', act_h='Actualités institutionnelles', act_all='Toutes les actualités',
  ev_e='Agenda scientifique', ev_h='Prochains événements', ev_all='Tout l’agenda', ev_add='Ajouter un événement',
  obs_e='Observatoire', obs_h='Connaître et représenter la communauté philosophique',
  obs_p='L’Observatoire recense les sociétés nationales, fédérations, associations, réseaux, départements et initiatives philosophiques, sur le continent et dans les diasporas. Chaque fiche publique ne retient que des informations vérifiées, avec leur source et leur date de vérification.',
  obs_l='Explorer la carte et le répertoire',
  soc_e='Sociétés et communautés', soc_h='Un réseau à rassembler',
  soc_p='Le CIAP se donne pour projet de rassembler les sociétés de philosophie. Les organisations recensées ci-dessous ne sont pas présentées comme membres : leur adhésion reste à confirmer.',
  soc_l='Voir le répertoire complet', soc_reg='Enregistrer sa société',
  pub_e='Publications', pub_h='La revue <i>Conséquence</i> et les publications',
  pub_p='Fondée à Cotonou en 1974, <i>Conséquence</i> renaît en 2026 avec un numéro spécial en hommage à Paulin J. Hountondji : seize contributions, en français et en anglais. Consultation en ligne gratuite ; téléchargement des articles après douze mois.',
  pub_l1='Sommaire du numéro', pub_l2='Ouvrages et actes',
  hou_e='Mémoire', hou_h='Espace Hountondji',
  hou_p='Initiateur et premier secrétaire général du CIAP en 1973, Paulin J. Hountondji (1942-2024) a donné au Conseil son exigence critique et son attention aux savoirs endogènes. L’Espace Hountondji rassemblera documents historiques, témoignages, hommages et références, sans enfermer le CIAP dans une orientation philosophique exclusive.',
  hou_l='Entrer dans l’Espace Hountondji', hou_c='Colloque international d’hommage à Paulin J. Hountondji, Cotonou, février 2025. Photo : Gilles-Christ Codjo.',
  tb='En mémoire de Tanella Boni (1954-2026), philosophe, poète et romancière, codirectrice de publication de <i>Conséquence</i>.', tb_l='Lire l’hommage du CIAP',
  hor_e='Horizons', hor_h='Une présence africaine dans le monde',
  tok_t='Tokyo 2028', tok_p='XXVIe Congrès mondial de philosophie, Université de Tokyo, 16–23 août 2028. Le CIAP prépare une participation africaine fédérée.', tok_s='Congrès confirmé par la FISP',
  eth_t='Éthiopie 2032', eth_p='Le CIAP soutient la candidature de l’Éthiopie à l’organisation du Congrès mondial de 2032.', eth_s='Candidature en cours',
  dia_t='Diasporas, Caraïbes, Suds', dia_p='Africana Philosophy, philosophies caribéennes et haïtiennes, dialogues Sud-Sud : des liens à tisser, dans le respect de l’autonomie de chaque tradition.', dia_s='Démarches à engager',
  hor_l='Tous les horizons',
 ),
 'en': dict(
  eyebrow='Inter-African Council for Philosophy · since 1973',
  h1='Africa of philosophies', sig='Federate. Represent. Connect.',
  lead='CIAP aims to bring together the philosophical societies and communities of Africa, the Caribbean and the diasporas, to represent them in international bodies, and to connect people, institutions and intellectual spaces.',
  b1='Get the announcements', b2='About the Council',
  dif_t='African Philosophy Diffusion', dif_h='Giving visibility to African philosophy: announcements, validated by CIAP, in your inbox.',
  dif_p='Conferences, calls for papers, grants, defences: a free mailing list, open to all, independent of CIAP membership.',
  dif_l='Submit an announcement',
  act_e='Council news', act_h='Institutional news', act_all='All news (in French)',
  ev_e='Scientific calendar', ev_h='Upcoming events', ev_all='Full calendar', ev_add='Add an event',
  obs_e='Observatory', obs_h='Knowing and representing the philosophical community',
  obs_p='The Observatory lists national societies, federations, associations, networks, departments and philosophical initiatives across the continent and the diasporas. Each public entry keeps only verified information, with its source and verification date.',
  obs_l='Explore the map and directory',
  soc_e='Societies and communities', soc_h='A network to bring together',
  soc_p='CIAP aims to bring philosophical societies together. The organisations listed below are not presented as members: their membership is still to be confirmed.',
  soc_l='Full directory', soc_reg='Register your society',
  pub_e='Publications', pub_h='The journal <i>Conséquence</i> and publications',
  pub_p='Founded in Cotonou in 1974, <i>Conséquence</i> returns in 2026 with a special issue in tribute to Paulin J. Hountondji: sixteen contributions in French and English. Free to read online; articles downloadable after twelve months.',
  pub_l1='Table of contents', pub_l2='Books and proceedings',
  hou_e='Memory', hou_h='Hountondji Space',
  hou_p='Initiator and first secretary general of CIAP in 1973, Paulin J. Hountondji (1942-2024) gave the Council its critical rigour and its attention to endogenous knowledge. The Hountondji Space will gather historical documents, testimonies, tributes and references, without confining CIAP to a single philosophical orientation.',
  hou_l='Enter the Hountondji Space', hou_c='International conference in tribute to Paulin J. Hountondji, Cotonou, February 2025. Photo: Gilles-Christ Codjo.',
  tb='In memory of Tanella Boni (1954-2026), philosopher, poet and novelist, co-editor of <i>Conséquence</i>.', tb_l='Read CIAP’s tribute',
  hor_e='Horizons', hor_h='An African presence in the world',
  tok_t='Tokyo 2028', tok_p='26th World Congress of Philosophy, University of Tokyo, 16–23 August 2028. CIAP is preparing a federated African participation.', tok_s='Congress confirmed by FISP',
  eth_t='Ethiopia 2032', eth_p='CIAP supports Ethiopia’s bid to host the 2032 World Congress.', eth_s='Bid in progress',
  dia_t='Diasporas, Caribbean, Global South', dia_p='Africana Philosophy, Caribbean and Haitian philosophies, South-South dialogues: links to build, respecting the autonomy of each tradition.', dia_s='Steps to be taken',
  hor_l='All horizons',
 )}

def accueil(en=False):
    t = TXT['en' if en else 'fr']
    b = '../' if en else ''
    acts = ''.join(f'<li><time datetime="{a["date"]}">{fdate(a["date"], en)}</time><div><span class="rub">{a["rubrique"]}</span>'
                   f'<a href="{b}{a["lien"]}"><b>{a["titre"]}</b></a><p>{a["resume"]}</p></div></li>' for a in ACTS[:3])
    evs = ''.join(ev_row(e, b, en) for e in sort_ev(EVTS)[:4])
    socs = [x for x in INST if x['type'] in ('societe_nationale', 'reseau')][:8]
    soc = ''.join(f'<li><span>{esc(x["pays"])}</span><b>{esc(x["nom"])}</b><em>{"Membership to be confirmed" if en else "Adhésion à confirmer"}</em></li>' for x in socs)
    body = f'''
<section class="hero" id="hero">
  <div class="hero-af" aria-hidden="true">{SILH}</div>
  <div class="wrap hero-in">
    <p class="eyebrow">{t["eyebrow"]}</p>
    <h1>{t["h1"]}</h1>
    <p class="sig">{t["sig"]}</p>
    <p class="lead">{t["lead"]}</p>
    <div class="acts"><a class="btn red" href="{b}diffusion.html">{t["b1"]}</a><a class="btn ghost" href="{b}le-ciap.html">{t["b2"]}</a></div>
  </div>
</section>

<section class="dif" id="diffusion" aria-labelledby="dif-h">
  <div class="wrap dif-in">
    <div><p class="eyebrow">{t["dif_t"]}</p><h2 id="dif-h">{t["dif_h"]}</h2><p>{t["dif_p"]}</p></div>
    <div>{dif_form("em-acc", en)}<a class="lk" href="{b}diffusion.html#proposer">{t["dif_l"]} →</a></div>
  </div>
</section>

<section class="blk" aria-labelledby="act-h"><div class="wrap">
  <div class="hd2"><p class="eyebrow">{t["act_e"]}</p><h2 id="act-h">{t["act_h"]}</h2><a class="lk" href="{b}actualites.html">{t["act_all"]} →</a></div>
  <ol class="news">{acts}</ol>
</div></section>

<section class="blk alt" aria-labelledby="ev-h"><div class="wrap">
  <div class="hd2"><p class="eyebrow">{t["ev_e"]}</p><h2 id="ev-h">{t["ev_h"]}</h2><a class="lk" href="{b}agenda.html">{t["ev_all"]} →</a></div>
  <ul class="evs">{evs}</ul>
  <p class="more"><a class="lk" href="{b}diffusion.html#proposer">{t["ev_add"]} →</a></p>
</div></section>

<section class="blk obs" aria-labelledby="obs-h"><div class="wrap two">
  <div><p class="eyebrow">{t["obs_e"]}</p><h2 id="obs-h">{t["obs_h"]}</h2><p class="lead2">{t["obs_p"]}</p>{"" if en else LEGENDE}
    <a class="btn line" href="{b}observatoire.html">{t["obs_l"]}</a></div>
  <a class="obs-fig" href="{b}observatoire.html#carte" aria-label="{t["obs_l"]}">{carte()}</a>
</div></section>

<section class="blk alt" aria-labelledby="soc-h"><div class="wrap">
  <div class="hd2"><p class="eyebrow">{t["soc_e"]}</p><h2 id="soc-h">{t["soc_h"]}</h2></div>
  <p class="lead2 narrow">{t["soc_p"]}</p>
  <ul class="socl">{soc}</ul>
  <p class="more"><a class="lk" href="{b}societes.html">{t["soc_l"]} →</a> <a class="lk" href="{b}societes.html#enregistrer">{t["soc_reg"]} →</a></p>
</div></section>

<section class="blk" aria-labelledby="pub-h"><div class="wrap pub">
  <a class="cov" href="{b}revue.html"><img src="{b}assets/couverture-2026.jpg" alt="{"Cover of" if en else "Couverture de"} Conséquence, {"relaunch special issue" if en else "numéro spécial de relance"}" width="600" height="850" loading="lazy"></a>
  <div><p class="eyebrow">{t["pub_e"]}</p><h2 id="pub-h">{t["pub_h"]}</h2><p class="lead2">{t["pub_p"]}</p>
    <p class="acts"><a class="btn line" href="{b}revue.html">{t["pub_l1"]}</a><a class="lk" href="{b}publications.html">{t["pub_l2"]} →</a></p></div>
</div></section>

<section class="blk hou" aria-labelledby="hou-h"><div class="wrap two">
  <figure><img src="{b}assets/cotonou/tribune-1200.jpg" alt="{t["hou_c"]}" width="1200" height="743" loading="lazy"><figcaption>{t["hou_c"]}</figcaption></figure>
  <div><p class="eyebrow">{t["hou_e"]}</p><h2 id="hou-h">{t["hou_h"]}</h2><p class="lead2">{t["hou_p"]}</p>
    <a class="btn line" href="{b}espace-hountondji.html">{t["hou_l"]}</a>
    <p class="tbm">{t["tb"]} <a class="lk" href="{b}memoire.html#hommage">{t["tb_l"]} →</a></p></div>
</div></section>

<section class="blk hor" aria-labelledby="hor-h"><div class="wrap">
  <div class="hd2"><p class="eyebrow">{t["hor_e"]}</p><h2 id="hor-h">{t["hor_h"]}</h2><a class="lk" href="{b}horizons.html">{t["hor_l"]} →</a></div>
  <div class="hz">
    <a href="{b}tokyo-2028.html"><span class="st">{t["tok_s"]}</span><h3>{t["tok_t"]}</h3><p>{t["tok_p"]}</p></a>
    <a href="{b}horizons.html#ethiopie-2032"><span class="st p">{t["eth_s"]}</span><h3>{t["eth_t"]}</h3><p>{t["eth_p"]}</p></a>
    <a href="{b}horizons.html#diasporas"><span class="st p">{t["dia_s"]}</span><h3>{t["dia_t"]}</h3><p>{t["dia_p"]}</p></a>
  </div>
</div></section>
'''
    title = 'CIAP — Inter-African Council for Philosophy' if en else 'CIAP — Conseil Inter-Africain de Philosophie · L’Afrique des philosophies'
    desc = (TXT['en']['lead'] if en else 'Le Conseil Inter-Africain de Philosophie (CIAP), fondé à Cotonou en 1973 : fédérer, représenter et relier les communautés philosophiques d’Afrique, des Caraïbes et des diasporas. Agenda, Observatoire, revue Conséquence.')
    page('en/index.html' if en else 'index.html', title, desc, body, cur=None, en=en, alt=True)

# ------------------------------------------------------------------ pages existantes (contenus conservés)
CRUMB = {'le-ciap': 'Le Conseil', 'statuts': 'Statuts', 'societes': 'Sociétés', 'adherer': 'Adhérer', 'partenaires': 'Partenaires', 'documents': 'Documents',
         'actualites': 'Actualités', 'medias': 'Médias', 'revue': 'Revue Conséquence', 'enseignement': 'Enseignement', 'tokyo-2028': 'Tokyo 2028',
         'congres': 'Congrès et rencontres', 'espace-membres': 'Espace membres', 'mentions-legales': 'Mentions légales', 'confidentialite': 'Confidentialité'}
PARENT = {0: ('Le Conseil', 'le-ciap.html'), 1: ('Observatoire', 'observatoire.html'), 2: ('Vie philosophique', 'actualites.html'),
          3: ('Publications', 'publications.html'), 4: ('Mémoire', 'memoire.html'), 5: ('Horizons', 'horizons.html')}

def anciennes():
    for p in sorted((R / 'src/pages').glob('*.html')):
        s = p.read_text(encoding='utf-8')
        meta = json.loads(re.match(r'<!--META (.*?) -->', s).group(1))
        body = s[s.find('-->') + 3:]
        after = ''
        if '<!--APRES-->' in body: body, after = body.split('<!--APRES-->')
        name = p.stem + '.html'
        if p.stem == 'le-ciap': body += FRAG['federer']
        cur = SECTION_OF.get(name)
        crumbs = []
        if cur is not None and PARENT[cur][1] != name: crumbs.append(PARENT[cur])
        crumbs.append((CRUMB.get(p.stem, meta['title']), name))
        ld = None
        if p.stem == 'revue':
            ld = {"@context": "https://schema.org", "@type": "Periodical", "name": "Conséquence", "publisher": {"@id": SITE + "/#ciap"},
                  "url": SITE + "/revue.html", "inLanguage": ["fr", "en"], "license": "https://creativecommons.org/licenses/by-nc-nd/4.0/"}
        page(name, meta['title'], meta['description'], body, cur=cur, crumbs=crumbs, legacy=True, after=after, ld=ld,
             noindex=(p.stem == 'espace-membres'))

# ------------------------------------------------------------------ nouvelles pages
def observatoire():
    by = {}
    for x in INST: by.setdefault(x['region'], []).append(x)
    REG = {'ouest': 'Afrique de l’Ouest', 'centre': 'Afrique centrale', 'est': 'Afrique de l’Est', 'australe': 'Afrique australe', 'nord': 'Afrique du Nord et Maghreb',
           'ocean_indien': 'Madagascar et océan Indien', 'pan': 'Réseaux panafricains, internationaux et diasporiques'}
    FISP = {'inconnu': 'Non renseignée', 'membre_declare': 'Membre (déclaré, à vérifier)', 'membre_verifie': 'Membre (vérifié)', 'non_membre': 'Non membre'}
    CIAP = {'a_confirmer': 'À confirmer', 'demarche_en_cours': 'Démarche en cours', 'membre_valide': 'Membre'}
    rep = ''
    for r, lab in REG.items():
        if r not in by: continue
        rep += f'<h3 class="reg">{lab}</h3><ul class="fiches">'
        for x in by[r]:
            web = f' · <a href="{esc(x["site_web"])}" rel="noopener" target="_blank">site</a>' if x.get('site_web') else ''
            rep += (f'<li><div><span class="pays">{esc(x["pays"])}</span><b>{esc(x["nom"])}</b><p>{x["presentation"]}</p></div>'
                    f'<dl><dt>CIAP</dt><dd>{CIAP[x["affiliation_ciap"]]}</dd><dt>FISP</dt><dd>{FISP[x["affiliation_fisp"]]}</dd>'
                    f'<dt>Vérifié le</dt><dd>{fdate(x["date_verification"]) if x.get("date_verification") else "à vérifier"}</dd></dl>'
                    f'<small>Source : <a href="{esc(x["sources"][0]["url"])}">{esc(x["sources"][0].get("libelle", "lien"))}</a>{web}</small></li>')
        rep += '</ul>'
    body = hero_inner('Observatoire de la vie philosophique', 'Connaître et représenter <em>la communauté philosophique</em>',
        'Un instrument de connaissance et de représentation des sociétés, associations, réseaux et institutions philosophiques d’Afrique, des Caraïbes et des diasporas.') + f'''
<section class="blk" id="carte"><div class="wrap two">
  <div><h2>Cartographie</h2><p class="lead2">La carte indique, pays par pays, l’état des données disponibles sur les sociétés nationales de philosophie.</p>{LEGENDE}
   <p class="note">Couverture visée : l’ensemble du continent, le Maghreb, Madagascar et les espaces insulaires, les mondes anglophone, lusophone, arabophone et hispanophone, Haïti et les Caraïbes, le Brésil et l’Amérique latine, l’Amérique du Nord, l’Europe et les diasporas.</p></div>
  <figure class="obs-fig big">{carte()}</figure>
</div></section>
<section class="blk alt" id="repertoire"><div class="wrap">
  <h2>Répertoire des institutions</h2>
  <p class="lead2 narrow">{len(INST)} fiches publiques, reprises de l’annuaire existant. Aucune organisation n’est présentée comme membre du CIAP sans validation par le bureau.</p>
  {rep}
  <div class="callout"><h3>Une fiche à corriger, une institution à ajouter ?</h3><p>Les sociétés, les correspondants du CIAP et les chercheurs peuvent signaler une erreur ou une information obsolète.</p>
   <p class="acts"><a class="btn red" href="mailto:{MAIL}?subject=Observatoire%20%E2%80%94%20signalement">Signaler une correction</a><a class="lk" href="societes.html#enregistrer">Enregistrer sa société →</a></p></div>
</div></section>
<section class="blk"><div class="wrap two">
  <div><h2>Le CIAP Observatory Agent</h2><p>Les données de l’Observatoire seront actualisées à partir d’une veille quotidienne (sites universitaires, sociétés savantes, revues, réseaux sociaux publics, correspondants). Chaque information conserve sa source et sa date de vérification ; rien n’est publié sans validation éditoriale.</p></div>
  <div><h2>Le réseau des correspondants</h2><p>Des correspondants, identifiés par pays, institution et espace linguistique, transmettront les annonces des régions où l’information scientifique circule peu en ligne. Pour devenir correspondant : <a href="mailto:{MAIL}?subject=Correspondant%20du%20CIAP">{MAIL}</a>.</p></div>
</div></section>'''
    page('observatoire.html', 'Observatoire de la vie philosophique — CIAP', 'Carte et répertoire des sociétés, associations, réseaux et institutions philosophiques d’Afrique, des Caraïbes et des diasporas, avec sources et dates de vérification.',
         body, cur=1, crumbs=[('Observatoire', 'observatoire.html')])

def ics(e):
    if not e.get('date_debut'): return None
    end = datetime.date.fromisoformat(e.get('date_fin') or e['date_debut']) + datetime.timedelta(days=1)
    return '\r\n'.join(['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//CIAP//Agenda//FR', 'BEGIN:VEVENT', f'UID:{e["id"]}@ciapphilo.org',
        f'DTSTAMP:{TODAY.replace("-", "")}T000000Z', f'DTSTART;VALUE=DATE:{e["date_debut"].replace("-", "")}', f'DTEND;VALUE=DATE:{end.isoformat().replace("-", "")}',
        f'SUMMARY:{e["titre"]}', f'LOCATION:{", ".join(x for x in [e.get("lieu"), e.get("pays")] if x)}', f'URL:{SITE}/evenements/{e["id"]}.html',
        'END:VEVENT', 'END:VCALENDAR', ''])

def agenda():
    rows = ''.join(ev_row(e, '') for e in sort_ev(EVTS))
    types = sorted({e['type'] for e in EVTS})
    filt = '<button class="on" data-t="all">Tout</button>' + ''.join(f'<button data-t="{t}">{TYPES[t]}</button>' for t in types)
    body = hero_inner('Vie philosophique', 'Agenda <em>scientifique</em>', 'Colloques, congrès, séminaires, journées d’étude, soutenances, appels à contributions, bourses et mobilités : la philosophie d’abord, sans exclure les initiatives interdisciplinaires pertinentes.') + f'''
<section class="blk"><div class="wrap">
  <div class="filt" id="evf" role="group" aria-label="Filtrer par type">{filt}</div>
  <ul class="evs" id="evl">{rows.replace('<li class="ev', '<li data-t="X" class="ev')}</ul>
  <div class="callout"><h3>Annoncer un événement</h3><p>Une seule validation suffit : l’annonce publiée dans l’agenda alimente aussi African Philosophy Diffusion et PALABRE.</p>
   <p class="acts"><a class="btn red" href="diffusion.html#proposer">Proposer une annonce</a><a class="lk" href="diffusion.html">S’inscrire à African Philosophy Diffusion →</a></p></div>
</div></section>'''
    # type par ligne
    for e in sort_ev(EVTS): body = body.replace('data-t="X"', f'data-t="{e["type"]}"', 1)
    page('agenda.html', 'Agenda scientifique — CIAP', 'Agenda des colloques, congrès, séminaires, appels à contributions et bourses en philosophie, en Afrique, dans les Caraïbes, les diasporas et dans le monde.',
         body, cur=2, crumbs=[('Vie philosophique', 'actualites.html'), ('Agenda', 'agenda.html')])
    for e in EVTS:
        lieu = ', '.join(x for x in [e.get('lieu'), e.get('pays')] if x) or 'À préciser'
        ic = ics(e)
        if ic: (R / 'evenements').mkdir(exist_ok=True); (R / f'evenements/{e["id"]}.ics').write_text(ic, encoding='utf-8')
        src = ''.join(f'<li><a href="{esc(s["url"])}">{esc(s.get("libelle") or s["url"])}</a></li>' for s in e['sources'])
        insc = f'<a class="btn red" href="{esc(e["lien_inscription"])}" rel="noopener" target="_blank">S’inscrire</a>' if e.get('lien_inscription') else ''
        cal = f'<a class="btn line" href="{e["id"]}.ics" download>Ajouter à mon agenda</a>' if ic else ''
        ld = {"@context": "https://schema.org", "@type": "Event", "name": e['titre'], "description": e['presentation'],
              "organizer": {"@type": "Organization", "name": e['organisateur']},
              "eventStatus": "https://schema.org/" + {"annule": "EventCancelled", "reporte": "EventPostponed"}.get(e['statut_evenement'], "EventScheduled"),
              "eventAttendanceMode": "https://schema.org/" + {"en_ligne": "OnlineEventAttendanceMode", "mixte": "MixedEventAttendanceMode"}.get(e.get('modalite'), "OfflineEventAttendanceMode"),
              "location": {"@type": "Place", "name": lieu}}
        if e.get('date_debut'): ld["startDate"] = e['date_debut']
        if e.get('date_fin'): ld["endDate"] = e['date_fin']
        body = f'''<section class="ph sm"><div class="wrap"><p class="eyebrow">{TYPES.get(e["type"])} · {STATUT[e["statut_evenement"]][0]}</p><h1>{ital(esc(e["titre"]))}</h1></div></section>
<section class="blk"><div class="wrap evp">
  <dl class="fiche">
   <dt>Dates</dt><dd>{esc(fperiode(e))}</dd><dt>Lieu</dt><dd>{esc(lieu)}</dd><dt>Organisateur</dt><dd>{esc(e["organisateur"])}</dd>
   <dt>Participation</dt><dd>{MODAL.get(e.get("modalite"))}</dd><dt>Langues</dt><dd>{esc(", ".join(e.get("langues") or []) or "À préciser")}</dd>
   <dt>Échéance</dt><dd>{fdate(e["echeance"]) if e.get("echeance") else "—"}</dd><dt>Statut</dt><dd>{STATUT[e["statut_evenement"]][0]}</dd>
   <dt>Vérifié le</dt><dd>{fdate(e["date_verification"])}</dd>
  </dl>
  <div><p class="lead2">{esc(e["presentation"])}</p><p class="acts">{insc}{cal}</p>
   <h2 class="h3">Source originale</h2><ul class="src">{src}</ul>
   <p class="more"><a class="lk" href="../agenda.html">← Tout l’agenda</a> <a class="lk" href="../diffusion.html#proposer">Signaler une erreur →</a></p></div>
</div></section>'''
        page(f'evenements/{e["id"]}.html', f'{e["titre"]} — Agenda du CIAP', f'{e["titre"]} · {fperiode(e)} · {lieu}. {e["presentation"]}'[:300], body,
             cur=2, crumbs=[('Agenda', 'agenda.html'), (esc(e['titre']), f'evenements/{e["id"]}.html')], ld=ld, og_type='article')

def diffusion():
    body = hero_inner('Vie philosophique', 'African Philosophy <em>Diffusion</em>', 'La lettre gratuite qui donne de la visibilité à la philosophie africaine : colloques, appels, bourses et publications, validés par le Conseil Inter-Africain de Philosophie avant envoi.') + f'''
<section class="blk dif2"><div class="wrap two">
  <div><h2>S’inscrire</h2><p class="lead2">Inscription gratuite, indépendante de l’adhésion au CIAP. Vous recevrez un courriel de confirmation ; chaque envoi comporte un lien de désinscription.</p>
   {dif_form("em-dif")}
   <p class="note">Votre adresse n’est ni publiée ni cédée. Voir la <a href="confidentialite.html">politique de confidentialité</a>. Les préférences par thème, langue et fréquence viendront dans un second temps.</p></div>
  <div><h2>Ce que vous recevrez</h2><ul class="tick"><li>Colloques, congrès, séminaires et journées d’étude</li><li>Appels à contributions et appels à communications</li><li>Bourses, financements et mobilités</li><li>Soutenances publiques, écoles scientifiques, ateliers</li><li>Publications des communautés philosophiques</li></ul>
   <p>Afrique, Maghreb, Madagascar et océan Indien, Caraïbes et Haïti, Brésil et Amérique latine, diasporas, Suds globaux : toutes les aires linguistiques.</p></div>
</div></section>
<section class="blk alt" id="proposer"><div class="wrap two">
  <div><h2>Proposer une annonce</h2><p class="lead2">Institutions, chercheurs et correspondants peuvent soumettre une annonce. Elle est vérifiée, dédoublonnée et validée par un modérateur avant d’être publiée dans l’agenda et diffusée.</p>
   <ol class="steps"><li>Réception</li><li>Structuration des informations</li><li>Vérification et dédoublonnage</li><li>Préparation du contenu</li><li>Validation par un modérateur</li><li>Publication sur le site</li><li>Diffusion par courriel</li><li>Archivage</li></ol>
   <p class="note">Annonces reçues par WhatsApp ou Telegram : transférez-les avec leur lien d’origine. Les affiches ne sont reproduites qu’avec autorisation.</p></div>
  <form class="pf" id="pf">
   <label>Titre de l’annonce *<input name="titre" required></label>
   <label>Type *<select name="type" required>{"".join(f'<option value="{k}">{v}</option>' for k, v in TYPES.items())}</select></label>
   <label>Organisateur *<input name="organisateur" required></label>
   <div class="r2"><label>Date de début<input type="date" name="debut"></label><label>Date de fin<input type="date" name="fin"></label></div>
   <div class="r2"><label>Lieu<input name="lieu"></label><label>Pays<input name="pays"></label></div>
   <div class="r2"><label>Participation<select name="modalite"><option>Sur place</option><option>En ligne</option><option>Sur place et en ligne</option></select></label><label>Langue(s)<input name="langues"></label></div>
   <label>Échéance éventuelle<input type="date" name="echeance"></label>
   <label>Lien source (page, publication, affiche) *<input type="url" name="source" required placeholder="https://"></label>
   <label>Lien d’inscription<input type="url" name="inscription" placeholder="https://"></label>
   <label>Présentation *<textarea name="presentation" rows="5" required></textarea></label>
   <label>Votre courriel *<input type="email" name="courriel" required></label>
   <label class="cons"><input type="checkbox" required> <span>J’atteste que ces informations sont publiques et que l’affiche, si elle est jointe, peut être reproduite.</span></label>
   <button class="btn red" type="submit">Envoyer l’annonce</button>
   <p class="note">Préversion : l’envoi prépare un courriel structuré vers {MAIL}, en attendant la file de modération en ligne.</p>
  </form>
</div></section>'''
    page('diffusion.html', 'African Philosophy Diffusion — Liste de diffusion scientifique gratuite', 'Inscrivez-vous gratuitement à African Philosophy Diffusion, la liste des annonces scientifiques africaines et internationales en philosophie, ou proposez une annonce.',
         body, cur=2, crumbs=[('Vie philosophique', 'actualites.html'), ('African Philosophy Diffusion', 'diffusion.html')])

def palabre():
    body = hero_inner('Vie philosophique', '<em>PALABRE</em>', 'Un espace de circulation et d’interaction autour de la vie scientifique — pas un réseau social généraliste.') + f'''
<section class="blk"><div class="wrap two">
  <div><h2>Ce que PALABRE permettra</h2><ul class="tick"><li>Soumettre une annonce scientifique ou un événement</li><li>Partager un appel à contributions ou une publication</li><li>Commenter une annonce</li><li>Enregistrer une information</li><li>Signaler une erreur ou une information obsolète</li></ul>
   <p>Les annonces resteront publiques ; contribuer et commenter demanderont un compte. Pas de messagerie privée, de compteurs de popularité ni d’algorithme de recommandation.</p></div>
  <div class="callout"><h3>Ouverture prévue en phase 3</h3><p>PALABRE s’appuiera sur la même base que l’agenda et African Philosophy Diffusion, avec une modération éditoriale et une charte de participation.</p>
   <p class="acts"><a class="btn red" href="diffusion.html#proposer">Proposer une annonce dès maintenant</a></p></div>
</div></section>
<section class="blk alt"><div class="wrap narrow"><h2>Règles de participation (projet)</h2>
 <ol class="steps v"><li>Des contributions liées à la vie scientifique : annonces, appels, publications, débats.</li><li>Des sources citées et des informations vérifiables.</li><li>Le respect des personnes, des traditions et des langues.</li><li>Aucune donnée personnelle de tiers, aucun document non autorisé.</li><li>Une modération a priori pour les nouveaux comptes.</li></ol></div></section>'''
    page('palabre.html', 'PALABRE — Espace participatif du CIAP', 'PALABRE, l’espace participatif du CIAP : annonces, appels, publications et commentaires autour de la vie philosophique. Ouverture prévue en phase 3.',
         body, cur=2, crumbs=[('Vie philosophique', 'actualites.html'), ('PALABRE', 'palabre.html')])

def publications():
    a_venir = [('Manuel interafricain de philosophie', 'Manuel'), ('Ouvrage sur le panafricanisme de Kwame Nkrumah', 'Ouvrage'),
               ('Biennale internationale de philosophie et des sciences de l’éducation : histoire et activités', 'Actes et documents'),
               ('Biennale de Tunis 2026', 'Actes et documents'), ('Journée d’étude en hommage à Tanella Boni', 'Actes')]
    lst = ''.join(f'<li><span class="rub">{k}</span><b>{t}</b><em>Après récupération des fichiers et validation des droits</em></li>' for t, k in a_venir)
    body = hero_inner('Publications', 'Revue, ouvrages <em>et productions scientifiques</em>', 'La revue <i>Conséquence</i>, les ouvrages, manuels et actes portés par le CIAP, et les nouveautés des communautés philosophiques.') + f'''
<section class="blk"><div class="wrap pub">
  <a class="cov" href="revue.html"><img src="assets/couverture-2026.jpg" alt="Couverture de Conséquence, numéro spécial de relance" width="600" height="850" loading="lazy"></a>
  <div><p class="eyebrow">Revue du CIAP depuis 1974</p><h2><i>Conséquence</i></h2>
   <p class="lead2">Numéro spécial de relance : <i>Hommage à Paulin J. Hountondji</i>. Consultation en ligne gratuite après publication ; téléchargement individuel des articles après douze mois ; licence CC BY-NC-ND 4.0, sous réserve de la validation des droits.</p>
   <p class="acts"><a class="btn line" href="revue.html">Sommaire et accès</a></p></div>
</div></section>
<section class="blk alt"><div class="wrap"><h2>À paraître sur le site</h2><p class="lead2 narrow">Espaces préparés pour les documents transmis au CIAP. Dates, métadonnées et droits seront vérifiés avant toute mise en ligne.</p><ul class="socl pubs">{lst}</ul></div></section>
<section class="blk"><div class="wrap narrow"><h2>Publications des communautés philosophiques</h2><p>Sociétés, départements et éditeurs peuvent signaler leurs parutions (ouvrages, revues, actes, recensions) : couverture autorisée, lien vers l’éditeur et source originale.</p><p class="acts"><a class="btn red" href="diffusion.html#proposer">Signaler une parution</a></p></div></section>'''
    page('publications.html', 'Publications — CIAP', 'La revue Conséquence, les ouvrages, manuels et actes du CIAP et les publications des communautés philosophiques africaines et diasporiques.',
         body, cur=3, crumbs=[('Publications', 'publications.html')])

def memoire():
    photos = ['accueil', 'tribune', 'panel', 'auditoire', 'dialogue', 'echanges', 'etudiants', 'lecture', 'photo-groupe', 'regie']
    gal = ''.join(f'<figure><img src="assets/cotonou/{p}-800.jpg" alt="Colloque d’hommage à Paulin J. Hountondji, Cotonou, 2025" width="800" height="533" loading="lazy"></figure>' for p in photos)
    body = hero_inner('Mémoire', 'Préserver la mémoire <em>philosophique et institutionnelle</em>', 'De Cotonou en 1973 à la relance de 2024 : l’histoire du Conseil, ses archives, ses photographies et les hommages à celles et ceux qui l’ont porté.') + f'''
<section class="blk"><div class="wrap two">
  <div><h2>Espace Hountondji</h2><p class="lead2">Un espace de mémoire institutionnelle et intellectuelle consacré à Paulin J. Hountondji, initiateur et figure fondatrice du CIAP.</p><a class="btn line" href="espace-hountondji.html">Entrer dans l’Espace Hountondji</a></div>
  <div><h2>Histoire du CIAP</h2><p class="lead2">Fondation à Cotonou le 3 janvier 1973, premier numéro de <i>Conséquence</i> en 1974, mise en veille, relance au Congrès mondial de Rome en 2024.</p><a class="btn line" href="le-ciap.html#histoire">Lire l’histoire</a></div>
</div></section>
<div id="hommage-wrap">{FRAG["hommage-tanella-boni"]}</div>
<section class="blk alt" id="archives"><div class="wrap"><h2>Archives et photographies</h2>
  <p class="lead2 narrow">Colloque international d’hommage à Paulin J. Hountondji, Cotonou, février 2025. Photographies : Gilles-Christ Codjo. Les archives de la relance à Rome et les documents historiques de Cotonou seront ajoutés après validation des droits.</p>
  <div class="gal2">{gal}</div></div></section>'''
    page('memoire.html', 'Mémoire — Histoire, archives et hommages du CIAP', 'Histoire du Conseil Inter-Africain de Philosophie depuis Cotonou (1973), Espace Hountondji, archives photographiques et hommage à Tanella Boni.',
         body, cur=4, crumbs=[('Mémoire', 'memoire.html')], legacy=True)

def hountondji():
    body = hero_inner('Mémoire', 'Espace <em>Hountondji</em>', 'Paulin J. Hountondji (1942-2024), initiateur et premier secrétaire général du Conseil Inter-Africain de Philosophie.') + f'''
<section class="blk"><div class="wrap two">
  <figure class="ph-fig"><img src="assets/cotonou/tribune-1200.jpg" alt="Tribune du colloque d’hommage à Paulin J. Hountondji, Cotonou, 2025" width="1200" height="743" loading="lazy"><figcaption>Colloque international d’hommage, Cotonou, février 2025. Photo : Gilles-Christ Codjo.</figcaption></figure>
  <div><h2>Son rôle dans la création du Conseil</h2><p class="lead2">Le 3 janvier 1973, à Cotonou, Paulin J. Hountondji fonde le CIAP avec Olu John Sodipo, Abdoulaye Elimane Kane, Kwasi Wiredu, Aloyse-Raymond Ndiaye et Henry Odera Oruka ; il en devient le premier secrétaire général. De 1985 à 1988, il compile un répertoire bibliographique de la recherche philosophique africaine.</p>
   <p>Son œuvre inspire le numéro de relance de <i>Conséquence</i>. L’Espace Hountondji honore cette mémoire fondatrice sans enfermer le CIAP dans une orientation philosophique exclusive : le Conseil reste ouvert à la pluralité des traditions.</p></div>
</div></section>
<section class="blk alt"><div class="wrap"><h2>Contenus en préparation</h2>
  <ul class="socl pubs"><li><span class="rub">Archives</span><b>Documents historiques</b><em>Statuts et textes de 1973-1974</em></li><li><span class="rub">Voix</span><b>Témoignages et hommages</b><em>Collectés auprès des membres et des proches, avec leur accord</em></li>
  <li><span class="rub">Bibliographie</span><b>Références</b><em>Œuvres de Paulin J. Hountondji et études consacrées à son œuvre</em></li><li><span class="rub">Images</span><b>Photographies authentiques</b><em>Après autorisation</em></li>
  <li><span class="rub">Savoirs endogènes</span><b>Un héritage en débat</b><em>Ressources et débats, intégrés à la vie philosophique et aux publications</em></li></ul>
  <p class="more"><a class="lk" href="revue.html">Le numéro de <i>Conséquence</i> en hommage à Paulin J. Hountondji →</a> <a class="lk" href="mailto:{MAIL}?subject=Espace%20Hountondji">Confier un document ou un témoignage →</a></p></div></section>'''
    page('espace-hountondji.html', 'Espace Hountondji — CIAP', 'Espace de mémoire consacré à Paulin J. Hountondji (1942-2024), initiateur et premier secrétaire général du Conseil Inter-Africain de Philosophie.',
         body, cur=4, crumbs=[('Mémoire', 'memoire.html'), ('Espace Hountondji', 'espace-hountondji.html')],
         ld={"@context": "https://schema.org", "@type": "Person", "name": "Paulin J. Hountondji", "birthDate": "1942", "deathDate": "2024", "memberOf": {"@id": SITE + "/#ciap"}})

def horizons():
    eth = FRAG['ethiopie-2032'].replace('<section class="eth-sec">', '<section class="eth-sec" id="ethiopie-2032">')
    body = hero_inner('Horizons', 'Une présence africaine <em>dans le monde</em>', 'Fédération internationale des sociétés de philosophie, Congrès mondial, diasporas, Caraïbes et coopérations Sud-Sud.') + f'''
<section class="blk"><div class="wrap"><h2>Partenariats effectifs et démarches en cours</h2>
 <table class="tbl"><thead><tr><th>Horizon</th><th>Situation</th><th>Pour aller plus loin</th></tr></thead><tbody>
  <tr><td>XXVIe Congrès mondial de philosophie, Tokyo, 16–23 août 2028</td><td><span class="st">Congrès confirmé</span> Participation africaine fédérée en préparation</td><td><a href="tokyo-2028.html">Cap sur Tokyo 2028</a></td></tr>
  <tr><td>Fédération internationale des sociétés de philosophie (FISP)</td><td><span class="st p">Démarche en cours</span> Affiliation du CIAP à préparer</td><td><a href="le-ciap.html">Le Conseil</a></td></tr>
  <tr><td>Congrès panafricain de philosophie, Addis-Abeba, 2028</td><td><span class="st p">En préparation</span></td><td><a href="evenements/congres-panafricain-addis-abeba-2028.html">Fiche de l’événement</a></td></tr>
  <tr><td>Candidature de l’Éthiopie au Congrès mondial de 2032</td><td><span class="st p">Soutien du CIAP</span></td><td><a href="#ethiopie-2032">Apporter son soutien</a></td></tr>
  <tr><td>African Philosophy Society (versant anglophone)</td><td><span class="st p">Lien à formaliser</span></td><td><a href="https://africanphilosophysociety.org/" target="_blank" rel="noopener">africanphilosophysociety.org</a></td></tr>
 </tbody></table>
 <p class="note">Seuls les partenariats signés sont présentés comme effectifs ; les autres lignes décrivent des projets ou des démarches.</p></div></section>
{eth}
<section class="blk alt" id="diasporas"><div class="wrap two">
  <div><h2>Diasporas, Caraïbes et Haïti</h2><p class="lead2">Africana Philosophy, philosophies caribéennes, haïtiennes et afrodescendantes : l’Observatoire et African Philosophy Diffusion couvriront ces espaces, dans le respect de la diversité et de l’autonomie de chaque tradition.</p></div>
  <div id="suds"><h2>Suds globaux et coopérations Sud-Sud</h2><p class="lead2">Brésil et Amérique latine, mondes lusophone, hispanophone et arabophone, Asie : des dialogues philosophiques entre les Suds à documenter et à relier.</p>
   <p class="acts"><a class="btn red" href="mailto:{MAIL}?subject=Horizons%20%E2%80%94%20coop%C3%A9ration">Proposer une coopération</a></p></div>
</div></section>'''
    page('horizons.html', 'Horizons internationaux — CIAP', 'Le CIAP dans le monde : FISP, Congrès mondial de philosophie Tokyo 2028, candidature de l’Éthiopie pour 2032, diasporas, Caraïbes, Haïti et coopérations Sud-Sud.',
         body, cur=5, crumbs=[('Horizons', 'horizons.html')], legacy=True)

def recherche():
    body = hero_inner('Recherche', 'Rechercher <em>sur le site</em>', 'Pages, événements, institutions et publications.') + '''
<section class="blk"><div class="wrap narrow"><form class="srch" role="search" onsubmit="return false"><label class="sr" for="q">Rechercher</label><input id="q" type="search" placeholder="Hountondji, Tokyo, appel à contributions…" autofocus></form><ol id="res" class="res"></ol></div></section>'''
    page('recherche.html', 'Rechercher — CIAP', 'Rechercher sur le site du Conseil Inter-Africain de Philosophie.', body, crumbs=[('Recherche', 'recherche.html')], noindex=True)

def plan():
    lis = ''.join(f'<li><a href="{h}"><b>{l}</b></a><ul>' + ''.join(f'<li><a href="{hh}">{ll}</a></li>' for ll, hh in subs) + '</ul></li>' for l, h, subs in NAV)
    body = hero_inner('Plan du site', 'Plan <em>du site</em>', 'Toutes les rubriques du site du CIAP.') + f'<section class="blk"><div class="wrap"><ul class="plan">{lis}</ul></div></section>'
    page('plan-du-site.html', 'Plan du site — CIAP', 'Plan du site du Conseil Inter-Africain de Philosophie.', body, crumbs=[('Plan du site', 'plan-du-site.html')])

def p404():
    body = hero_inner('Erreur 404', 'Page <em>introuvable</em>', 'L’adresse demandée n’existe pas ou a changé.') + '<section class="blk"><div class="wrap"><p class="acts"><a class="btn red" href="/index.html">Retour à l’accueil</a><a class="lk" href="/recherche.html">Rechercher →</a></p></div></section>'
    page('404.html', 'Page introuvable — CIAP', 'Page introuvable.', body, noindex=True)
    PAGES.pop()

# ------------------------------------------------------------------ fichiers techniques
def techniques():
    idx = [{"u": p, "t": t, "d": d, "x": x[:1500]} for p, t, d, x in PAGES]
    (R / 'assets/recherche.json').write_text(json.dumps(idx, ensure_ascii=False), encoding='utf-8')
    excl = {'recherche.html', 'espace-membres.html'}
    urls = ''.join(f'<url><loc>{SITE}/{"" if p == "index.html" else p.replace("index.html", "")}</loc><lastmod>{TODAY}</lastmod></url>\n' for p, *_ in PAGES if p not in excl)
    (R / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding='utf-8')
    (R / 'robots.txt').write_text(f'User-agent: *\nDisallow: /espace-membres.html\nDisallow: /recherche.html\nDisallow: /imports/\nDisallow: /src/\nDisallow: /tools/\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')

if __name__ == '__main__':
    accueil(); accueil(en=True); anciennes(); observatoire(); agenda(); diffusion(); palabre(); publications(); memoire(); hountondji(); horizons(); recherche(); plan(); p404()
    techniques()
    print(len(PAGES), 'pages')
