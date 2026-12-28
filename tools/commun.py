"""Fonctions communes : dates, statuts et types d'annonces (site et lettre)."""
import re, html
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
    if a[:4] == b[:4]:
        ja, jb = int(a[8:]), int(b[8:])
        if en: return f'{MONTHS[int(a[5:7])-1]} {ja} – {MONTHS[int(b[5:7])-1]} {jb}, {a[:4]}'
        return f'{ja}{"er" if ja == 1 else ""} {MOIS[int(a[5:7])-1]} – {jb}{"er" if jb == 1 else ""} {MOIS[int(b[5:7])-1]} {a[:4]}'
    return f'{fdate(a, en)} – {fdate(b, en)}'

STATUT = {'confirme': ('Confirmé', 'Confirmed'), 'en_preparation': ('En préparation', 'In preparation'),
          'programme_a_venir': ('Programme à venir', 'Programme to come'), 'date_a_fixer': ('Date à fixer', 'Date to be set'),
          'a_annoncer': ('À annoncer', 'To be announced'), 'reporte': ('Reporté', 'Postponed'), 'annule': ('Annulé', 'Cancelled')}
TYPES = {'congres': 'Congrès', 'colloque': 'Colloque', 'conference': 'Conférence', 'seminaire': 'Séminaire', 'journee_etude': 'Journée d’étude',
         'soutenance': 'Soutenance', 'atelier': 'Atelier', 'ecole': 'École scientifique', 'appel': 'Appel à contributions', 'bourse': 'Bourse',
         'mobilite': 'Mobilité', 'vie_du_conseil': 'Vie du Conseil', 'autre': 'Événement'}
MODAL = {'presentiel': 'Sur place', 'en_ligne': 'En ligne', 'mixte': 'Sur place et en ligne', None: 'À préciser'}

def sort_ev(evs):
    return sorted(evs, key=lambda e: (e.get('date_debut') or (re.findall(r'\d{4}', e.get('date_texte') or '9999') or ['9999'])[0] + '-12-31'))


# --------------------------------------------------------------- libellés bilingues de l'agenda (FR, EN)
TYPES['publication'] = 'Publication'
TYPES_EN = {'congres': 'Congress', 'colloque': 'Conference', 'conference': 'Lecture', 'seminaire': 'Seminar', 'journee_etude': 'Study day',
            'soutenance': 'Thesis defence', 'atelier': 'Workshop', 'ecole': 'Summer or winter school', 'appel': 'Call for papers', 'bourse': 'Grant or fellowship',
            'mobilite': 'Mobility', 'publication': 'Publication', 'vie_du_conseil': 'Council life', 'autre': 'Event'}
MODAL_EN = {'presentiel': 'On site', 'en_ligne': 'Online', 'mixte': 'On site and online', None: 'To be confirmed'}
LANGUES = {'fr': ('Français', 'French'), 'en': ('Anglais', 'English'), 'pt': ('Portugais', 'Portuguese'), 'ar': ('Arabe', 'Arabic'),
           'es': ('Espagnol', 'Spanish'), 'sw': ('Swahili', 'Swahili'), 'de': ('Allemand', 'German'), 'multilingue': ('Multilingue', 'Multilingual')}
DISCIPLINES = {'philosophie_africaine': ('Philosophie africaine', 'African philosophy'), 'philosophie': ('Philosophie (générale)', 'Philosophy (general)'),
               'philosophie_politique': ('Philosophie politique', 'Political philosophy'), 'ethique': ('Éthique', 'Ethics'),
               'epistemologie': ('Épistémologie', 'Epistemology'), 'esthetique': ('Esthétique', 'Aesthetics'),
               'histoire_philosophie': ('Histoire de la philosophie', 'History of philosophy'), 'etudes_africaines': ('Études africaines', 'African studies'),
               'sciences_sociales': ('Sciences sociales', 'Social sciences'), 'religions': ('Religions et théologie', 'Religion and theology'),
               'litterature': ('Littérature et arts', 'Literature and the arts'), 'interdisciplinaire': ('Interdisciplinaire', 'Interdisciplinary')}
PAYS_EN = {'Afrique du Sud': 'South Africa', 'Algérie': 'Algeria', 'Angola': 'Angola', 'Bénin': 'Benin', 'Botswana': 'Botswana', 'Burkina Faso': 'Burkina Faso',
  'Burundi': 'Burundi', 'Cameroun': 'Cameroon', 'Cap-Vert': 'Cape Verde', 'Centrafrique': 'Central African Republic', 'Comores': 'Comoros', 'Congo': 'Congo',
  'RD Congo': 'DR Congo', 'République démocratique du Congo': 'Democratic Republic of the Congo', "Côte d’Ivoire": "Côte d’Ivoire", 'Djibouti': 'Djibouti',
  'Égypte': 'Egypt', 'Érythrée': 'Eritrea', 'Eswatini': 'Eswatini', 'Éthiopie': 'Ethiopia', 'Gabon': 'Gabon', 'Gambie': 'Gambia', 'Ghana': 'Ghana',
  'Guinée': 'Guinea', 'Guinée-Bissau': 'Guinea-Bissau', 'Guinée équatoriale': 'Equatorial Guinea', 'Kenya': 'Kenya', 'Lesotho': 'Lesotho', 'Liberia': 'Liberia',
  'Libye': 'Libya', 'Madagascar': 'Madagascar', 'Malawi': 'Malawi', 'Mali': 'Mali', 'Maroc': 'Morocco', 'Maurice': 'Mauritius', 'Mauritanie': 'Mauritania',
  'Mozambique': 'Mozambique', 'Namibie': 'Namibia', 'Niger': 'Niger', 'Nigeria': 'Nigeria', 'Ouganda': 'Uganda', 'Rwanda': 'Rwanda',
  'Sao Tomé-et-Principe': 'São Tomé and Príncipe', 'Sénégal': 'Senegal', 'Seychelles': 'Seychelles', 'Sierra Leone': 'Sierra Leone', 'Somalie': 'Somalia',
  'Soudan': 'Sudan', 'Soudan du Sud': 'South Sudan', 'Tanzanie': 'Tanzania', 'Tchad': 'Chad', 'Togo': 'Togo', 'Tunisie': 'Tunisia', 'Zambie': 'Zambia',
  'Zimbabwe': 'Zimbabwe', 'Haïti': 'Haiti', 'Brésil': 'Brazil', 'France': 'France', 'Belgique': 'Belgium', 'Suisse': 'Switzerland', 'Canada': 'Canada',
  'États-Unis': 'United States', 'Royaume-Uni': 'United Kingdom', 'Allemagne': 'Germany', 'Italie': 'Italy', 'Espagne': 'Spain', 'Portugal': 'Portugal',
  'Japon': 'Japan', 'Chine': 'China', 'Inde': 'India', 'En ligne': 'Online'}
def pays(p, en=False): return (PAYS_EN.get(p, p) if en else p) if p else ''

# régions de l'agenda (filtre) : d'après le pays, ou le champ "region" de la fiche
REGIONS = {'ouest': ('Afrique de l’Ouest', 'West Africa'), 'centre': ('Afrique centrale', 'Central Africa'), 'est': ('Afrique de l’Est et Corne', 'East Africa and the Horn'),
           'australe': ('Afrique australe', 'Southern Africa'), 'nord': ('Afrique du Nord et Maghreb', 'North Africa and the Maghreb'),
           'ocean_indien': ('Madagascar et océan Indien', 'Madagascar and the Indian Ocean'), 'europe': ('Europe', 'Europe'),
           'ameriques': ('Amériques et Caraïbes', 'Americas and the Caribbean'), 'asie': ('Asie', 'Asia'), 'en_ligne': ('En ligne', 'Online'),
           'plusieurs': ('Plusieurs régions', 'Several regions')}
_R = {'ouest': 'Bénin Burkina Faso Cap-Vert Côte d’Ivoire Gambie Ghana Guinée Guinée-Bissau Liberia Mali Mauritanie Niger Nigeria Sénégal Sierra Leone Togo',
      'centre': 'Cameroun Centrafrique Congo RD Congo Gabon Guinée équatoriale Sao Tomé-et-Principe Tchad Burundi Rwanda Angola',
      'est': 'Djibouti Érythrée Éthiopie Kenya Ouganda Somalie Soudan Soudan du Sud Tanzanie',
      'australe': 'Afrique du Sud Botswana Eswatini Lesotho Malawi Mozambique Namibie Zambie Zimbabwe',
      'nord': 'Algérie Égypte Libye Maroc Tunisie', 'ocean_indien': 'Madagascar Maurice Comores Seychelles',
      'europe': 'France Belgique Suisse Royaume-Uni Allemagne Italie Espagne Portugal', 'ameriques': 'Haïti Brésil Canada États-Unis', 'asie': 'Japon Chine Inde'}
PAYS_REGION = {}
for _k, _v in _R.items():
    for _p in sorted(PAYS_EN, key=len, reverse=True):
        if _p in _v and _p not in PAYS_REGION: PAYS_REGION[_p] = _k
def region_de(e):
    if e.get('region'): return e['region']
    if e.get('pays'): return PAYS_REGION.get(e['pays'], '')
    if (e.get('lieu') or '').startswith('En ligne') or e.get('modalite') == 'en_ligne': return 'en_ligne'
    if 'diaspora' in (e.get('lieu') or ''): return 'plusieurs'
    return ''
