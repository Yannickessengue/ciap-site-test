import re
"""Publications & recherches, Manuel interafricain, Biennale (BIPSEFA), actualités associées.
Appelé par integrer.py. Contenus tirés des documents transmis au CIAP (plaquette du manuel,
avant-propos de la Biennale, programme de la 4e édition, page de l'éditeur PAARI)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
PUB = json.loads((R / 'data/publications.json').read_text(encoding='utf-8'))
MAIL = 'contact@ciapphilo.org'
TYPES = {'manuel': 'Manuel', 'ouvrage': 'Ouvrage', 'actes': 'Actes de colloque', 'revue': 'Revue', 'projet': 'Projet de recherche'}

def esc(s):
    import html
    return html.escape(s or '', quote=True)

def carte(p):
    if p['lien'].startswith('biennale.html#'):
        # pas encore de fiche éditeur : pas de lien qui renverrait la page sur elle-même
        meta = ' · '.join(x for x in [p.get('editeur'), p.get('annee')] if x)
        det = f'<p class="pb-det">{esc(p["details"])}</p>' if p.get('details') else ''
        return (f'<article class="pb" id="{p["id"]}"><div class="pb-cov"><img src="{p["couverture"]}" alt="Couverture : {esc(p["titre"])}" loading="lazy" width="600" height="920"></div>'
                f'<div class="pb-tx"><span class="pb-k">{TYPES.get(p["type"], "")}</span><h3><i>{esc(p["titre"])}</i></h3><p class="pb-a">{esc(p["auteurs"])}</p>'
                f'<p class="pb-m">{esc(meta)}</p><p>{esc(p["resume"])}</p>{det}<p class="note">Lien vers la fiche de l’éditeur à ajouter.</p></div></article>')
    ext = ' target="_blank" rel="noopener"' if p.get('externe') else ''
    meta = ' · '.join(x for x in [p.get('editeur'), p.get('annee')] if x)
    det = f'<p class="pb-det">{esc(p["details"])}</p>' if p.get('details') else ''
    return (f'<article class="pb" id="{p["id"]}"><a class="pb-cov" href="{esc(p["lien"])}"{ext}><img src="{p["couverture"]}" alt="Couverture : {esc(p["titre"])}" loading="lazy" width="600" height="920"></a>'
            f'<div class="pb-tx"><span class="pb-k">{TYPES.get(p["type"], "")}</span><h3><i>{esc(p["titre"])}</i></h3><p class="pb-a">{esc(p["auteurs"])}</p>'
            f'<p class="pb-m">{esc(meta)}</p><p>{esc(p["resume"])}</p>{det}<a class="lk" href="{esc(p["lien"])}"{ext}>{esc(p["lien_libelle"])} →</a></div></article>')

def pages(nouvelle, phero):
    une = ''.join(carte(p) for p in PUB['publications'][:2])
    autres = ''.join(carte(p) for p in PUB['publications'][2:])
    projets = ''.join(carte(p) for p in PUB['projets']) if PUB['projets'] else ''
    main = phero('Publications &amp; recherches', 'Faire connaître <em>la recherche africaine</em>',
                 'Ouvrages, manuels, actes de colloques et projets de recherche menés en Afrique et dans les diasporas : un espace pour les valoriser et les faire circuler.',
                 'Publications &amp; recherches') + f'''
<section>
  <div class="wrap">
    <div class="eyebrow">À la une</div><h2>Parutions <em>récentes</em></h2>
    <div class="pbs une2">{une}</div>
  </div>
</section>
<section style="background:var(--paper)">
  <div class="wrap">
    <div class="eyebrow">Biennale internationale (BIPSEFA)</div><h2>Ouvrages <em>collectifs</em></h2>
    <p class="lead">Trois volumes de la collection « Évaluer » (L’Harmattan), dont deux issus des éditions de la Biennale internationale de philosophie et des sciences de l’éducation.</p>
    <div class="pbs">{autres}</div>
  </div>
</section>
<section id="projets">
  <div class="wrap two">
    <div><div class="eyebrow">Projets de recherche africains</div><h2>Présenter <em>un projet</em></h2>
      <p class="lead">Programmes de recherche, équipes, thèses, chantiers éditoriaux, bases de données : le CIAP met en valeur dans ses actualités les projets de recherche africains et diasporiques.</p>
      {projets or '<p>Les premiers projets présentés apparaîtront ici.</p>'}</div>
    <div class="propose col"><h3>Comment proposer un projet</h3>
      <ul class="tick"><li>Titre et porteurs du projet</li><li>Institution(s) et pays</li><li>Résumé en quelques lignes</li><li>Calendrier, résultats ou publications</li><li>Lien, image ou logo autorisés</li></ul>
      <a class="btn red" href="mailto:{MAIL}?subject=Projet%20de%20recherche%20%C3%A0%20pr%C3%A9senter">Proposer un projet</a>
      <p class="note">Le CIAP vérifie les informations avant publication. Pour une parution, utilisez le même courriel en précisant l’éditeur et le lien de commande.</p></div>
  </div>
</section>'''
    nouvelle('publications.html', 'Publications & recherches — CIAP', 'Ouvrages, manuels, actes de colloques et projets de recherche africains mis en valeur par le Conseil Inter-Africain de Philosophie.', main,
             ld={"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "item": {"@type": "Book", "name": p['titre'], "author": p['auteurs'], "publisher": p['editeur']}} for i, p in enumerate(PUB['publications'])]})

    # ---------------- Manuel interafricain
    notions1 = ['L’Obligation morale', 'La Liberté', 'L’Existence', 'L’Histoire', 'Dieu et la Religion', 'Culture et Civilisation', 'L’Humanité', 'Conscience et Inconscient',
                'Autrui', 'Décoloniser, Désaliéner', 'Langage et Communication', 'La Violence', 'Droit et Justice', 'L’État, la Nation', 'Le Développement, l’Idée de Progrès', 'Le Travail', 'L’Art']
    notions2 = ['La Technique', 'Mythe et Raison', 'Perception, Mémoire, Imagination', 'L’Idée de Science', 'Logique et Mathématique', 'Théorie et Expérience',
                'La Connaissance du Vivant', 'Les Sciences de l’Homme', 'La Vérité', 'La Philosophie']
    main = phero('Publications', 'Manuel interafricain <em>de philosophie</em>',
                 'Le premier manuel interafricain de philosophie pour les classes des lycées, aux éditions Les Classiques africains. Ouvrage dédié à Paulin J. Hountondji.', 'Manuel interafricain') + f'''
<section>
  <div class="wrap pub-hd">
    <figure class="pb-big"><img src="assets/publications/manuel-interafricain.jpg" alt="Couverture du manuel : Philosophie, Manuel interafricain, classes des lycées" width="600" height="936"></figure>
    <div>
      <h2><i>Philosophie</i>. <em>Manuel interafricain, classes des lycées</em></h2>
      <dl class="fiche"><dt>Auteurs</dt><dd>Souleymane Bachir Diagne, Yacouba Konaté, Charles Zacharie Bowao, Danièle Dona-Fologo, Abel Kouvouama</dd>
        <dt>Éditeur</dt><dd>Les Classiques africains (Côte d’Ivoire)</dd><dt>Parution</dt><dd>2025</dd>
        <dt>Préface</dt><dd>Niamkey Koffi</dd><dt>Postface</dt><dd>Charles Zacharie Bowao</dd><dt>Dédicace</dt><dd>À Paulin J. Hountondji</dd></dl>
      <div class="cta2"><a class="btn red" href="assets/documents/manuel-interafricain-de-philosophie-plaquette.pdf" download>Télécharger la plaquette (PDF, 545 Ko)</a></div>
    </div>
  </div>
</section>
<section style="background:var(--paper)">
  <div class="wrap two">
    <div><h2>L’histoire <em>d’un manuel</em></h2>
      <p>Dans l’Afrique francophone des années 1980, la guerre froide pèse sur les programmes : l’enseignement de la philosophie est parfois réduit à des doctrines officielles. Du 18 au 21 mars 1985, un colloque interafricain réuni à l’université de Dakar sur « La philosophie et son enseignement » recommande d’enseigner véritablement la philosophie.</p>
      <p>En décembre 1988, un second colloque international se tient à Yamoussoukro, avec le soutien du gouvernement ivoirien et de l’UNESCO : une centaine de professeurs de toute l’Afrique francophone y définissent un programme interafricain commun et encouragent l’inscription d’auteurs africains au cœur des notions étudiées.</p>
      <p>Paulin J. Hountondji, Souleymane Bachir Diagne, Abel Kouvouama, Yacouba Konaté et Charles Zacharie Bowao sont chargés de l’écriture. Le programme, issu de la coopération de quatorze pays, est expérimenté en classe ; le manuel reçoit l’agrément du ministère ivoirien de l’Éducation nationale en août 2012 et paraît finalement en 2025.</p></div>
    <div><h2>Une approche <em>par notions</em></h2>
      <p>Les auteurs ont privilégié l’approche notionnelle plutôt que thématique, à partir de textes choisis : chaque notion ouvre des interrogations transdisciplinaires et cultive la liberté de jugement de l’élève. Des problématiques à forte résonance pour l’Afrique — décoloniser, désaliéner, le développement et l’idée de progrès — y côtoient les questions contemporaines du numérique, des réseaux sociaux ou du genre.</p>
      <p>Comme le souligne la postface, la notion de philosophie vient en dernier, « comme pour dire que la discussion se poursuivra ».</p></div>
  </div>
</section>
<section>
  <div class="wrap"><h2>Sommaire</h2>
    <div class="two top"><div><h3>L’homme et la société</h3><ol class="notions">{''.join(f'<li>{n}</li>' for n in notions1)}</ol></div>
      <div><h3>La connaissance</h3><ol class="notions" start="18">{''.join(f'<li>{n}</li>' for n in notions2)}</ol></div></div>
    <p class="more"><a class="lk" href="assets/documents/manuel-interafricain-de-philosophie-plaquette.pdf" download>Télécharger la plaquette de présentation (PDF) →</a> <a class="lk" href="espace-hountondji.html">L’Espace Hountondji →</a></p></div>
</section>'''
    nouvelle('manuel-interafricain.html', 'Manuel interafricain de philosophie (classes des lycées) — CIAP',
             'Philosophie, Manuel interafricain pour les classes des lycées (Les Classiques africains, 2025) : S. B. Diagne, Y. Konaté, C. Z. Bowao, D. Dona-Fologo, A. Kouvouama. Plaquette en PDF.', main,
             ld={"@context": "https://schema.org", "@type": "Book", "name": "Philosophie. Manuel interafricain, classes des lycées", "datePublished": "2025",
                 "author": [{"@type": "Person", "name": n} for n in ['Souleymane Bachir Diagne', 'Yacouba Konaté', 'Charles Zacharie Bowao', 'Danièle Dona-Fologo', 'Abel Kouvouama']],
                 "publisher": {"@type": "Organization", "name": "Les Classiques africains"}, "inLanguage": "fr", "educationalLevel": "Lycée"})

    # ---------------- Biennale (BIPSEFA)
    livres = ''.join(carte(p) for p in PUB['publications'] if p['id'] in ('emancipation-de-soi', 'penser-la-formation', 'ethique-formation-professionnelle'))
    main = phero('Congrès &amp; rencontres', 'La Biennale internationale <em>de philosophie et des sciences de l’éducation</em>',
                 'Un rendez-vous scientifique né à Brazzaville en 2020, devenu la Biennale internationale de philosophie et des sciences de l’éducation et de la formation des Afriques (BIPSEFA). Le CIAP était partenaire de la 4e édition, à Tunis.', 'Biennale (BIPSEFA)') + f'''
<section>
  <div class="wrap pub-hd">
    <figure class="pb-big"><img src="assets/publications/biennale-tunis-2026.jpg" alt="Affiche du programme de la 4e édition de la Biennale, Tunis, 4-8 novembre 2026" width="497" height="703"></figure>
    <div><div class="eyebrow">4e édition · Tunis · 4-8 novembre 2026</div>
      <h2>Former au commun et à l’universel. <em>Éduquer l’humanité qui vient au risque de l’humain</em></h2>
      <p class="lead">La 4e édition s’est tenue du 4 au 8 novembre 2026 au Collège de Tunis pour la Philosophie, à la Cité de la culture Chedli-Klibi. Trois journées scientifiques — conférences, ateliers en salle et en ligne — ont été suivies de deux journées de découverte culturelle (Dougga, Testour, Musée du Bardo, Sidi Bou Saïd, Carthage).</p>
      <p>Le Conseil Inter-Africain de Philosophie en était partenaire : son président, le professeur Abdoulaye Elimane Kane, est intervenu à la cérémonie d’ouverture. La Biennale était organisée par l’association BIPSEFA et le Collège pour la Philosophie de Tunis, avec des universités, laboratoires et sociétés savantes d’Afrique et d’Europe.</p>
      <div class="cta2"><a class="btn red" href="assets/documents/biennale-bipsefa-tunis-2026-programme.pdf" download>Télécharger le programme (PDF, 6 Mo)</a><a class="btn dark" href="https://bipsefa.org" target="_blank" rel="noopener">Site de la BIPSEFA</a></div></div>
  </div>
</section>
<section style="background:var(--paper)">
  <div class="wrap two">
    <div><h2>Les origines <em>du projet</em></h2>
      <p>Tout part d’une journée scientifique organisée le 27 novembre 2019 à Brazzaville, dans les locaux de l’Agence universitaire de la Francophonie, sur « Les sciences de l’éducation dans le champ éducatif : pratiques actuelles et perspectives ». L’idée, soumise à Béatrice P. Ondongo-Okoua, cheffe de parcours Masters en sciences de l’éducation à l’École normale supérieure, reçoit le soutien décisif de Charles Zacharie Bowao, du département de philosophie.</p>
      <p>Un an plus tard, l’École normale supérieure et l’École doctorale de philosophie de l’Université Marien Ngouabi lancent la Biennale : la 1re édition se tient à Brazzaville les 19 et 20 novembre 2020, en présence et à distance, sur le thème « L’émancipation de soi par le savoir : l’école est-elle encore le lieu d’émancipation de l’homme ? ».</p></div>
    <div><h2>Les éditions</h2>
      <table class="tbl2"><tbody>
        <tr><th>1re</th><td>Brazzaville, 19-20 novembre 2020</td></tr>
        <tr><th>2e</th><td>Brazzaville, annoncée du 23 au 25 novembre 2022</td></tr>
        <tr><th>3e</th><td>Abidjan, novembre 2024</td></tr>
        <tr><th>4e</th><td>Tunis, 4-8 novembre 2026</td></tr>
      </tbody></table>
      <p class="note">Depuis janvier 2025, la Biennale est portée par l’Association pour la Biennale internationale de philosophie et des sciences de l’éducation et de la formation des Afriques (BIPSEFA).</p></div>
  </div>
</section>
<section id="publications">
  <div class="wrap"><h2>Les <em>publications</em></h2><p class="lead">Les travaux de la Biennale donnent lieu à des ouvrages collectifs dans la collection « Évaluer » de L’Harmattan.</p>
    <div class="pbs">{livres}</div></div>
</section>'''
    nouvelle('biennale.html', 'Biennale internationale de philosophie et des sciences de l’éducation (BIPSEFA) — CIAP',
             'La Biennale internationale de philosophie et des sciences de l’éducation et de la formation des Afriques : origines (Brazzaville, 2020), 4e édition à Tunis du 4 au 8 novembre 2026, programme en PDF et publications.', main,
             ld={"@context": "https://schema.org", "@type": "Event", "name": "4e Biennale internationale de philosophie et des sciences de l’éducation et de la formation des Afriques",
                 "startDate": "2026-11-04", "endDate": "2026-11-08", "location": {"@type": "Place", "name": "Collège de Tunis pour la Philosophie, Cité de la culture Chedli-Klibi, Tunis"},
                 "organizer": [{"@type": "Organization", "name": "BIPSEFA", "url": "https://bipsefa.org"}, {"@type": "Organization", "name": "Collège pour la Philosophie de Tunis"}]})

ACTUS = [
 ('5', 'décembre 2026', 'Publication', '<i>Le Panafricanisme de Kwame Nkrumah</i> vient de paraître',
  'Sous la direction de Bilakani Tonyeme et Patrice Yengo, les actes d’un colloque consacré au consciencisme, à l’unité et au développement : 524 pages, 37 contributeurs (PAARI Éditeur, 2 décembre 2026).',
  'https://paari-editeur.com/produit/le_panafricanisme_de_kwame_nkrumah/', 'Commander l’ouvrage →'),
 ('5', 'décembre 2026', 'Publication', 'Le <i>Manuel interafricain de philosophie</i> pour les lycées',
  'Fruit des colloques de Dakar (1985) et de Yamoussoukro (1988), le manuel de S. B. Diagne, Y. Konaté, C. Z. Bowao, D. Dona-Fologo et A. Kouvouama, dédié à Paulin J. Hountondji, est paru aux Classiques africains.',
  'manuel-interafricain.html', 'Présentation et plaquette PDF →'),
 ('8', 'novembre 2026', 'Vie du Conseil', 'Le CIAP partenaire de la 4e Biennale de philosophie et des sciences de l’éducation à Tunis',
  'Du 4 au 8 novembre 2026, au Collège de Tunis pour la Philosophie : « Former au commun et à l’universel. Éduquer l’humanité qui vient au risque de l’humain ». Le président du CIAP est intervenu à l’ouverture.',
  'biennale.html', 'Lire la publication →'),
]

def article(j, m, tag, titre, texte, lien, lib):
    ext = ' target="_blank" rel="noopener"' if lien.startswith('http') else ''
    return (f'<article class="nw" data-t="{tag}"><div class="nwd"><b>{j}</b><span>{m}</span></div><div><span class="tag p">{tag}</span>'
            f'<h3>{titre}</h3><p>{texte}</p><a href="{lien}"{ext}>{lib}</a></div></article>')

MOIS_N = {m: i + 1 for i, m in enumerate(['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'])}
def date_art(a):
    j = re.search(r'<div class="nwd"><b>([^<]*)</b><span>([^<]*)</span>', a)
    jour, mois = j.group(1), j.group(2).split()
    if len(mois) == 1: return f'{mois[0]}-02-01'   # numéro de relance de Conséquence : février 2026
    return f'{mois[1]}-{MOIS_N[mois[0]]:02d}-{int(jour) if jour.isdigit() else 1:02d}'

# actualités écrites en HTML (message du président du 1er janvier 2027)
NW_BRUTS = ['''<article class="nw" data-t="Vie du Conseil"><div class="nwd"><b>1</b><span>janvier 2027</span></div><div><span class="tag p">Vie du Conseil</span><h3>Le CIAP : pour un réseau panafricain de philosophie</h3><p>Circulaire du Pr Abdoulaye Élimane Kane, président du CIAP, aux responsables des départements, facultés, instituts et sociétés de philosophie d’Afrique, accompagnée des vœux du Conseil pour 2027. Versions française, anglaise, espagnole et portugaise.</p><a href="circulaire-2027.html">Lire le message du président →</a></div></article>''']

def actualites_html(s):
    # actualités : toutes les publications, de la plus récente à la plus ancienne
    m = re.search(r'<div id="news">(.*?)</div>\s*</div>\s*<aside', s, re.S)
    arts = re.findall(r'<article class="nw".*?</article>', m.group(1), re.S) + [article(*a) for a in ACTUS] + NW_BRUTS
    arts.sort(key=date_art, reverse=True)
    return s[:m.start(1)] + ''.join(arts) + s[m.end(1):]

UNE = '''<div class="une">
      <a class="c" href="manuel-interafricain.html"><div class="im" style="background-image:url(assets/publications/manuel-interafricain.jpg);background-color:#fff;background-size:contain;background-repeat:no-repeat"></div><div class="tx"><div class="k">Publication · 2025</div><h3>Le <i>Manuel interafricain de philosophie</i></h3><p>Le manuel des lycées né des colloques de Dakar et de Yamoussoukro, dédié à Paulin J. Hountondji. Plaquette à télécharger.</p></div></a>
      <a class="c" href="https://paari-editeur.com/produit/le_panafricanisme_de_kwame_nkrumah/" target="_blank" rel="noopener"><div class="im" style="background-image:url(assets/publications/panafricanisme-nkrumah.jpg);background-position:center 20%"></div><div class="tx"><div class="k">Parution · décembre 2026</div><h3><i>Le Panafricanisme de Kwame Nkrumah</i></h3><p>Consciencisme, unité et développement : sous la direction de Bilakani Tonyeme et Patrice Yengo (PAARI Éditeur).</p></div></a>
      <a class="c" href="biennale.html"><div class="im" style="background-image:url(assets/publications/biennale-tunis-2026.jpg);background-position:center 30%"></div><div class="tx"><div class="k">Rencontre · Tunis 2026</div><h3>4e Biennale de philosophie et des sciences de l’éducation</h3><p>Le CIAP partenaire de l’édition tunisienne : « Former au commun et à l’universel ».</p></div></a>
    </div>'''
