"""African Philosophy Diffusion — un courriel par annonce validée (modèle Émetis).

python3 tools/annonce.py <identifiant-de-l-annonce>
Produit courriels/apd-<identifiant>.txt (objet + texte brut, à envoyer à l'adresse de la liste)
et courriels/apd-<identifiant>.html (même contenu, sobrement mis en forme).
"""
import json, sys, pathlib, html
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'tools'))
from commun import fdate, fperiode, STATUT, TYPES
SITE = 'https://ciapphilo.org'

def annonce(ev):
    lieu = ', '.join(x for x in [ev.get('lieu'), ev.get('pays')] if x) or 'À préciser'
    objet = f'[APD] {TYPES.get(ev["type"], "Annonce")} — {ev["titre"]} — {fperiode(ev)}, {lieu}'
    lignes = [('Organisateur', ev['organisateur']), ('Dates', fperiode(ev)), ('Lieu', lieu), ('Langue(s)', ', '.join(ev.get('langues') or []) or 'À préciser'),
              ('Date limite', fdate(ev['echeance']) if ev.get('echeance') else None), ('Statut', STATUT[ev['statut_evenement']][0]),
              ('Inscription', ev.get('lien_inscription')), ('Source originale', ev['sources'][0]['url'] if ev.get('sources') else None),
              ('Fiche sur le site', f'{SITE}/evenements/{ev["id"]}.html')]
    lignes = [(k, v) for k, v in lignes if v]
    pied = ('—\nAfrican Philosophy Diffusion · liste de diffusion du Conseil Inter-Africain de Philosophie (CIAP)\n'
            'Annonce vérifiée par le CIAP le ' + fdate(ev['date_verification']) + '. Vérifiez les détails auprès des organisateurs.\n'
            f'Proposer une annonce : {SITE}/diffusion.html#proposer · Se désinscrire : {{{{LIEN_DESINSCRIPTION}}}}')
    txt = f'Objet : {objet}\n\n{ev["titre"]}\n\n{ev.get("presentation", "")}\n\n' + '\n'.join(f'{k} : {v}' for k, v in lignes) + '\n\n' + pied + '\n'
    rows = ''.join(f'<tr><td style="padding:3px 14px 3px 0;color:#6B6B6B;vertical-align:top;white-space:nowrap;">{k}</td><td style="padding:3px 0;color:#2B2B2B;">'
                   + (f'<a href="{html.escape(v)}" style="color:#2B2B2B;">{html.escape(v)}</a>' if v.startswith('http') else html.escape(v)) + '</td></tr>' for k, v in lignes)
    h = f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{html.escape(objet)}</title></head>
<body style="margin:0;padding:24px 16px;background:#FFFFFF;font:400 15px/1.6 Arial,Helvetica,sans-serif;color:#3F3F3F;">
<div style="max-width:620px;">
<div style="font:700 12px/1.4 Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#9A6A0E;">African Philosophy Diffusion · {html.escape(TYPES.get(ev["type"], "Annonce"))}</div>
<h1 style="font:400 24px/1.3 Georgia,serif;color:#2B2B2B;margin:8px 0 12px;">{html.escape(ev["titre"])}</h1>
<p style="margin:0 0 16px;">{html.escape(ev.get("presentation", ""))}</p>
<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="font-size:14px;">{rows}</table>
<p style="margin:24px 0 0;padding-top:12px;border-top:1px solid #E2E2DE;font-size:12px;color:#6B6B6B;">African Philosophy Diffusion · liste de diffusion du Conseil Inter-Africain de Philosophie (CIAP).<br>
Annonce vérifiée par le CIAP le {fdate(ev["date_verification"])}. Vérifiez les détails auprès des organisateurs.<br>
<a href="{SITE}/diffusion.html#proposer" style="color:#2B2B2B;">Proposer une annonce</a> · <a href="{{{{LIEN_DESINSCRIPTION}}}}" style="color:#2B2B2B;">Se désinscrire</a></p>
</div></body></html>
'''
    return objet, txt, h

if __name__ == '__main__':
    evs = {x['id']: x for x in json.loads((R / 'data/evenements.json').read_text(encoding='utf-8'))['evenements']}
    ev = evs[sys.argv[1]]
    if ev['statut_publication'] != 'publie': sys.exit('Annonce non validée : rien à diffuser.')
    objet, txt, h = annonce(ev)
    d = R / 'courriels'; d.mkdir(exist_ok=True)
    (d / f'apd-{ev["id"]}.txt').write_text(txt, encoding='utf-8'); (d / f'apd-{ev["id"]}.html').write_text(h, encoding='utf-8')
    print(objet)
