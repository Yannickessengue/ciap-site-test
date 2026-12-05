"""Import des données du CIAP Observatory Agent (ou d'un formulaire) dans la file de validation.

Usage : python3 tools/importer.py imports/2026-12-05-agent.json
Le fichier contient {"evenements": [...], "institutions": [...]}.
Rien n'est publié automatiquement : chaque nouvel élément entre avec statut_publication = "en_attente".
Un élément déjà connu (même identifiant, ou même titre + date, ou même source) met à jour la fiche
existante sans changer son statut de publication, et la modification est consignée dans l'historique.
"""
import json, sys, re, unicodedata, datetime, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
TODAY = datetime.date.today().isoformat()

def slug(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:70]

def cle(x, kind):
    if kind == 'evenements':
        return slug(x.get('titre', '')) + '|' + (x.get('date_debut') or x.get('date_texte') or '')
    return slug(x.get('nom', '')) + '|' + slug(x.get('pays', ''))

REQUIS = {'evenements': ['titre', 'type', 'organisateur', 'sources', 'date_verification'],
          'institutions': ['nom', 'pays', 'type', 'sources', 'date_verification']}

def importer(chemin, origine='observatory_agent'):
    lot = json.loads(pathlib.Path(chemin).read_text(encoding='utf-8'))
    rapport = {'nouveaux': 0, 'mis_a_jour': 0, 'rejetes': []}
    for kind in ('evenements', 'institutions'):
        cible = R / f'data/{kind}.json'
        base = json.loads(cible.read_text(encoding='utf-8'))
        items = base[kind]
        index = {cle(x, kind): x for x in items}
        ids = {x['id']: x for x in items}
        urls = {s['url']: x for x in items for s in x.get('sources', [])}
        for x in lot.get(kind, []):
            manque = [k for k in REQUIS[kind] if not x.get(k)]
            if manque:
                rapport['rejetes'].append({'element': x.get('titre') or x.get('nom'), 'champs_manquants': manque}); continue
            exist = ids.get(x.get('id')) or index.get(cle(x, kind)) or next((urls[s['url']] for s in x['sources'] if s['url'] in urls), None)
            if exist:
                change = {k: v for k, v in x.items() if k not in ('id', 'statut_publication', 'historique') and exist.get(k) != v}
                if change:
                    srcs = {s['url']: s for s in exist.get('sources', []) + x.get('sources', [])}
                    exist.update(change); exist['sources'] = list(srcs.values())
                    exist.setdefault('historique', []).append({'date': TODAY, 'action': 'mise à jour : ' + ', '.join(sorted(change)), 'par': origine})
                    rapport['mis_a_jour'] += 1
            else:
                x.setdefault('id', slug(x.get('titre') or x.get('nom')))
                x['statut_publication'] = 'en_attente'
                x['origine'] = x.get('origine', origine)
                x['historique'] = [{'date': TODAY, 'action': 'import', 'par': origine}]
                items.append(x); rapport['nouveaux'] += 1
        cible.write_text(json.dumps(base, ensure_ascii=False, indent=1), encoding='utf-8')
    return rapport

if __name__ == '__main__':
    print(json.dumps(importer(sys.argv[1]), ensure_ascii=False, indent=1))
