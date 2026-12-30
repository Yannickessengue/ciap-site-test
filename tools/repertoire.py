"""Répertoire des sites philosophiques africains (ressources numériques) — consigne du 29 décembre 2026.
Données : data/repertoire.json (seules les fiches « verifie » sont publiées).
Pages : repertoire-sites.html, repertoire-sites/<id>.html (FR) et leurs versions anglaises (en/…),
visuels d'aperçu sobres 1200×630 tirés du logo officiel (assets/og/repertoire/<id>.jpg)."""
import json, pathlib, urllib.parse
from commun import esc
R = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://ciapphilo.org'
MAIL = 'contact@ciapphilo.org'
D = json.loads((R / 'data/repertoire.json').read_text(encoding='utf-8'))
PUB = [e for e in D['entries'] if e['verification']['statut'] == 'verifie']
ATT = [e for e in D['entries'] if e['verification']['statut'] != 'verifie']
OG_IMG = {}
OG_TITLE = {}   # og:title = nom de l'entité pour les fiches   # nom de page -> chemin de l'image d'aperçu (lu par integrer.seo)
CAT_ORDER = ['dept', 'soc', 'research', 'student', 'network', 'blog']
PARTENAIRE = 'Page partenaire officielle'

def L(en, fr, e_): return e_ if en else fr
def fdate(d, en):
    y, m, j = d.split('-'); mois = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
    mo = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    return f'{int(j)} {mo[int(m)-1]} {y}' if en else f'{int(j)} {mois[int(m)-1]} {y}'

# ------------------------------------------------------------------ visuels d'aperçu (Facebook)
def visuels():
    from PIL import Image, ImageDraw, ImageFont
    out = R / 'assets/og/repertoire'; out.mkdir(parents=True, exist_ok=True)
    logo = Image.open(R / 'assets/logo-color.png').convert('RGBA'); logo.thumbnail((230, 150))
    B = str(R / 'assets/fonts/manrope-700.ttf'); N = str(R / 'assets/fonts/manrope-400.ttf')
    def wrap(d, t, f, w):
        ls, cur = [], ''
        for m in t.split():
            x = (cur + ' ' + m).strip()
            if d.textlength(x, font=f) <= w: cur = x
            else: ls.append(cur); cur = m
        return ls + [cur]
    def img(path, titre, l1, l2):
        im = Image.new('RGB', (1200, 630), '#F4F4F0'); d = ImageDraw.Draw(im)
        im.paste(logo, (80, 64), logo)
        d.text((80, 250), 'RÉPERTOIRE DES SITES · DIRECTORY OF WEBSITES', font=ImageFont.truetype(B, 22), fill='#AD3026')
        for size in (64, 56, 48, 42):
            f = ImageFont.truetype(B, size); ls = wrap(d, titre, f, 1040)
            if len(ls) <= 2: break
        ls = ls[:3]; y = 292
        for l_ in ls: d.text((80, y), l_, font=f, fill='#222324'); y += int(size * 1.18)
        d.text((80, y + 18), l1, font=ImageFont.truetype(N, 30), fill='#222324')
        d.text((80, 560), l2, font=ImageFont.truetype(N, 24), fill='#55534c')
        im.save(path, 'JPEG', quality=86, optimize=True)
    for e in PUB:
        p = out / f'{e["id"]}.jpg'
        img(p, e['name'], e['country_fr'] if e['country_fr'] == e['country_en'] else f'{e["country_fr"]} · {e["country_en"]}', f'CIAP/IACP · ciapphilo.org/repertoire-sites')
    img(out / 'repertoire.jpg', 'Les lieux de la philosophie en Afrique', 'Philosophical spaces across Africa', f'{len(PUB)} ressources · CIAP/IACP · ciapphilo.org')

# ------------------------------------------------------------------ pages
def fb(url): return 'https://www.facebook.com/sharer/sharer.php?u=' + urllib.parse.quote(url, safe='')
def fiche_url(e, en): return f'{SITE}/{"en/" if en else ""}repertoire-sites/{e["id"]}.html'
def suggest(en):
    sub = urllib.parse.quote(L(en, 'Répertoire des sites : proposer une ressource', 'Directory of websites: suggesting a resource'))
    body = urllib.parse.quote(L(en, 'Nom de l’entité :\nPays :\nAdresse du site (URL) :\nCatégorie :\nCourte présentation :\nSource publique :\n', 'Name of the entity:\nCountry:\nWebsite address (URL):\nCategory:\nShort description:\nPublic source:\n'))
    return f'mailto:{MAIL}?subject={sub}&body={body}'

def carte(e, en):
    part = e['link_type'].startswith(('Page partenaire', 'Page du partenaire'))
    t = (f'<article class="rp-c" id="{e["id"]}"><p class="rp-k">{esc(e["category_en" if en else "category_fr"])} · {esc(e["language"])}</p>'
         f'<h3><a href="repertoire-sites/{e["id"]}.html">{esc(e["name"])}</a></h3>')
    if not e['summary_fr'].startswith('Ressource institutionnelle :') and ' / ' not in e['unit']:
        t += f'<p class="rp-u">{esc(e["unit"])}</p>'
    t += f'<p>{esc(e["summary_en" if en else "summary_fr"])}</p>'
    if part: t += f'<p class="rp-p">{L(en, "Page sur le site d’un partenaire, et non site propre.", "Page on a partner’s website, not a website of its own.")}</p>'
    t += (f'<p class="rp-d">{esc(e["domain"])}</p><div class="rp-a"><a class="btn red" href="{esc(e["url"])}" target="_blank" rel="noopener noreferrer">{L(en, "Visiter le site", "Visit website")} <span aria-hidden="true">↗</span></a>'
          f'<a class="lk" href="{fb(fiche_url(e, en))}" target="_blank" rel="noopener noreferrer">{L(en, "Partager sur Facebook", "Share on Facebook")}</a></div>'
          f'<p class="rp-n">{L(en, "Vérifié le", "Checked on")} {fdate(e["verification"]["date"], en)} · <a href="{esc(e["source_url"])}" target="_blank" rel="noopener noreferrer">{L(en, "Source", "Source")}</a></p></article>')
    return t

def liste(en):
    k = 'country_en' if en else 'country_fr'
    loc = 'en' if en else 'fr'
    import locale  # tri alphabétique sans accents, propre à chaque langue
    def cle(s):
        import unicodedata
        return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower().replace('’', '')
    pays = sorted({e[k] for e in PUB}, key=cle)
    out = ''
    for p in pays:
        xs = sorted([e for e in PUB if e[k] == p], key=lambda e: cle(e['name']))
        out += f'<section class="rp-g" data-pays="{esc(p)}"><h3 class="rp-h">{esc(p)} <small>{len(xs)}</small></h3><div class="rp-grid">' + ''.join(carte(e, en) for e in xs) + '</div></section>'
    return out, pays

def main_liste(en, phero):
    corps, pays = liste(en)
    cats = [c for c in CAT_ORDER if any(e['category'] == c for e in PUB)]
    libc = {e['category']: e['category_en' if en else 'category_fr'] for e in PUB}
    opt_p = ''.join(f'<option value="{esc(p)}">{esc(p)}</option>' for p in pays)
    opt_c = ''.join(f'<option value="{c}">{esc(libc[c])}</option>' for c in cats)
    head = phero(L(en, 'Observatoire · Ressources numériques', 'Observatory · Digital resources'),
                 L(en, 'Les lieux de la philosophie <em>en Afrique</em>', 'Philosophical spaces <em>across Africa</em>'),
                 L(en, 'Découvrir, pays par pays, les sites des départements, sociétés savantes, centres de recherche, collectifs et réseaux philosophiques du continent et de ses îles.',
                   'Discover, country by country, the websites of philosophy departments, learned societies, research centres, student groups and networks across the continent and its islands.'),
                 L(en, '<a href="observatoire.html">Observatoire</a> · Répertoire des sites', '<a href="observatoire.html">Observatory</a> · Directory of websites'))
    return head + f'''
<section class="rp">
  <div class="wrap">
    <p class="rp-stats"><b>{len(PUB)}</b> {L(en, "ressources vérifiées", "checked resources")} · <b>{len(pays)}</b> {L(en, "pays", "countries")} · {L(en, "liste mise à jour le", "list updated on")} {fdate(D["date"], en)}</p>
    <form class="rp-f" role="search" onsubmit="return false">
      <label class="fld"><span>{L(en, "Rechercher", "Search")}</span><input id="rp-q" type="search" placeholder="{L(en, "Nom, domaine, pays, mot-clé…", "Name, domain, country, keyword…")}" autocomplete="off"></label>
      <label class="fld"><span>{L(en, "Pays", "Country")}</span><select id="rp-p"><option value="">{L(en, "Tous les pays", "All countries")}</option>{opt_p}</select></label>
      <label class="fld"><span>{L(en, "Type de ressource", "Resource type")}</span><select id="rp-c"><option value="">{L(en, "Toutes les catégories", "All categories")}</option>{opt_c}</select></label>
    </form>
    <p class="rp-r" id="rp-r" role="status" aria-live="polite"></p>
    <div id="rp-l">{corps}</div>
    <p class="rp-vide" id="rp-v" hidden>{L(en, "Aucun résultat. Essayez un autre terme ou retirez un filtre.", "No results. Try another term or remove a filter.")}</p>
    <div class="propose"><div><h3>{L(en, "Une ressource manque au répertoire ?", "Is a resource missing?")}</h3>
      <p>{L(en, "Signalez un site, un collectif ou une association : le secrétariat vérifie le lien et les informations avant publication. Aucune inscription n’est demandée.", "Tell us about a website, group or association: the secretariat checks the link and the information before publication. No registration needed.")}</p></div>
      <a class="btn red" href="{suggest(en)}">{L(en, "Proposer une ressource", "Suggest a resource")}</a></div>
    <p class="note rp-avert">{L(en, "Ce répertoire recense des ressources numériques ; il complète l’<a href='observatoire.html'>Observatoire</a> des institutions et l’<a href='societes.html'>annuaire des sociétés</a>. Le référencement ne présume d’aucune affiliation au CIAP ni à la FISP. Les liens sont vérifiés à la date indiquée sur chaque fiche ; les fiches non vérifiées ne sont pas publiées.",
      "This directory lists digital resources; it complements the <a href='observatoire.html'>Observatory</a> of institutions and the <a href='societes.html'>directory of societies</a>. Inclusion implies no affiliation with IACP or FISP. Links are checked on the date shown on each entry; unchecked entries are not published.")}</p>
  </div>
</section>'''

def main_fiche(e, en, phero):
    part = e['link_type'].startswith(('Page partenaire', 'Page du partenaire'))
    pays = e['country_en' if en else 'country_fr']
    head = phero(L(en, 'Répertoire des sites', 'Directory of websites') + ' · ' + esc(pays), esc(e['name']),
                 esc(e['summary_en' if en else 'summary_fr']),
                 L(en, '<a href="observatoire.html">Observatoire</a> · <a href="repertoire-sites.html">Répertoire des sites</a> · ', '<a href="observatoire.html">Observatory</a> · <a href="repertoire-sites.html">Directory of websites</a> · ') + esc(e['name']))
    dl = [(L(en, 'Pays', 'Country'), esc(pays)), (L(en, 'Entité', 'Entity'), esc(e['unit'])),
          (L(en, 'Catégorie', 'Category'), esc(e['category_en' if en else 'category_fr'])), (L(en, 'Langue(s) du site', 'Website language(s)'), esc(e['language'])),
          (L(en, 'Type de lien', 'Link type'), L(en, 'Page sur le site d’un partenaire, et non site propre', 'Page on a partner’s website, not a website of its own') if part else L(en, 'Site ou page institutionnels', 'Institutional website or page')),
          (L(en, 'Adresse directe', 'Direct link'), f'<a href="{esc(e["url"])}" target="_blank" rel="noopener noreferrer">{esc(e["url"])}</a>'),
          (L(en, 'Source publique', 'Public source'), f'<a href="{esc(e["source_url"])}" target="_blank" rel="noopener noreferrer">{esc(e["domain"] if e["source_url"] == e["url"] else urllib.parse.urlsplit(e["source_url"]).netloc)}</a>'),
          (L(en, 'Vérifié le', 'Checked on'), fdate(e['verification']['date'], en)),
          (L(en, 'Affiliation FISP', 'FISP affiliation'), L(en, 'non renseignée', 'not recorded') if e['fisp_member'] is None else (L(en, 'membre', 'member') if e['fisp_member'] else L(en, 'non membre', 'not a member')))]
    return head + f'''
<section>
  <div class="wrap two rp-fi">
    <div><dl class="rp-dl">{"".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in dl)}</dl>
      <div class="rp-a"><a class="btn red" href="{esc(e["url"])}" target="_blank" rel="noopener noreferrer">{L(en, "Visiter le site", "Visit website")} <span aria-hidden="true">↗</span></a>
        <a class="btn line" href="{fb(fiche_url(e, en))}" target="_blank" rel="noopener noreferrer">{L(en, "Partager sur Facebook", "Share on Facebook")}</a></div>
      <p class="note">{L(en, "Le référencement ne présume d’aucune affiliation au CIAP. Une information à corriger ?", "Inclusion implies no affiliation with IACP. Something to correct?")} <a href="mailto:{MAIL}?subject={urllib.parse.quote(("Repertoire des sites : correction - " if not en else "Directory of websites: correction - ") + e["name"])}">{MAIL}</a></p></div>
    <div class="propose col"><h3>{L(en, "Le répertoire", "The directory")}</h3><p>{L(en, f"{len(PUB)} ressources vérifiées, classées par pays.", f"{len(PUB)} checked resources, by country.")}</p>
      <a class="lk" href="repertoire-sites.html">{L(en, "Retour au répertoire →", "Back to the directory →")}</a></div>
  </div>
</section>'''

JS = '''<script>(function(){var q=document.getElementById('rp-q');if(!q)return;var p=document.getElementById('rp-p'),c=document.getElementById('rp-c'),r=document.getElementById('rp-r'),v=document.getElementById('rp-v');
var N=function(s){return(s||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase()};var F=%s;
var cards=[].slice.call(document.querySelectorAll('.rp-c')).map(function(a){return{el:a,g:a.closest('.rp-g'),t:N(a.textContent+' '+(F[a.id]||'')),c:a.getAttribute('data-c')}});
function go(){var t=N(q.value.trim()),n=0;cards.forEach(function(x){var ok=(!t||x.t.indexOf(t)>-1)&&(!p.value||x.g.getAttribute('data-pays')===p.value)&&(!c.value||x.c===c.value);x.el.hidden=!ok;if(ok)n++});
[].forEach.call(document.querySelectorAll('.rp-g'),function(g){var k=g.querySelectorAll('.rp-c:not([hidden])').length;g.hidden=!k;g.querySelector('small').textContent=k});
r.textContent=n+' '+(n>1?'%s':'%s');v.hidden=n>0}
[q,p,c].forEach(function(e){e.addEventListener('input',go);e.addEventListener('change',go)});go()})();</script>'''

def js(en):
    extra = {e['id']: ' '.join([e['country_fr'], e['country_en'], e['category_fr'], e['category_en'], e['summary_fr'], e['summary_en'], e['url']]) for e in PUB}
    return JS % (json.dumps(extra, ensure_ascii=False), L(en, 'ressources affichées', 'resources shown'), L(en, 'ressource affichée', 'resource shown'))

def pages(nouvelle, phero, EN_MAIN, en_main):
    visuels()
    def avec_cat(h):  # catégorie lisible par le filtre
        for e in PUB: h = h.replace(f'<article class="rp-c" id="{e["id"]}">', f'<article class="rp-c" id="{e["id"]}" data-c="{e["category"]}">')
        return h
    OG_IMG['repertoire-sites.html'] = OG_IMG['en/repertoire-sites.html'] = 'assets/og/repertoire/repertoire.jpg'
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Les lieux de la philosophie en Afrique", "url": SITE + '/repertoire-sites.html', "inLanguage": ["fr", "en"]}
    nouvelle('repertoire-sites.html', 'Répertoire des sites philosophiques africains — CIAP',
             f'Les lieux de la philosophie en Afrique : {len(PUB)} sites de départements, sociétés, centres de recherche, collectifs et réseaux, classés par pays et vérifiés par le CIAP.',
             avec_cat(main_liste(False, phero)) + js(False), ld=ld)
    EN_MAIN['repertoire-sites.html'] = {'main': en_main(avec_cat(main_liste(True, phero)) + js(True)), '_title': 'Directory of African philosophy websites — IACP',
        '_desc': f'Philosophical spaces across Africa: {len(PUB)} websites of departments, societies, research centres, student groups and networks, by country, checked by IACP.'}
    for e in PUB:
        name = f'repertoire-sites/{e["id"]}.html'
        OG_IMG[name] = OG_IMG['en/' + name] = f'assets/og/repertoire/{e["id"]}.jpg'
        OG_TITLE[name] = e['name']
        ld = {"@context": "https://schema.org", "@type": "Organization" if e['category'] != 'dept' else "CollegeOrUniversity", "name": e['name'], "url": e['url'],
              "address": {"@type": "PostalAddress", "addressCountry": e['country_en']}}
        nouvelle(name, f'{e["name"]} — Répertoire des sites philosophiques · CIAP', f'{e["summary_fr"]} {e["country_fr"]}.', main_fiche(e, False, phero), ld=ld, depth=1)
        EN_MAIN[name] = {'main': en_main(main_fiche(e, True, phero)), '_title': f'{e["name"]} — Directory of philosophy websites · IACP', '_desc': f'{e["summary_en"]} {e["country_en"]}.'}
