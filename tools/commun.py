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

