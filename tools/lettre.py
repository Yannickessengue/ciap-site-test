"""African Philosophy Diffusion — préparation automatique de la lettre.

python3 tools/lettre.py --numero 0 --date 2026-12-07 [--edito "texte"]
Produit lettres/apd-<numero>.html à partir des annonces validées (statut « publie ») de data/evenements.json
et des actualités du CIAP (data/actualites.json). Le HTML est conçu pour les messageries :
tableaux, styles en ligne, largeur 600 px, images hébergées sur ciapphilo.org.
À coller dans l'éditeur de l'outil Newsletter d'Infomaniak (bloc « code HTML »).
"""
import json, html, pathlib, argparse, datetime, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'tools'))
from commun import fperiode, fdate, STATUT, TYPES, ital, sort_ev  # mêmes règles que le site

SITE = 'https://ciapphilo.org'
GRIS, OCRE, DOUX, PERLE, ROUGE, INK, TXT, MUTED, LINE = '#626262', '#DA9919', '#F4CE76', '#F4F4F2', '#B52B20', '#2B2B2B', '#3F3F3F', '#6B6B6B', '#E2E2DE'
SERIF = "Georgia,'Times New Roman',serif"
SANS = "Lato,Arial,Helvetica,sans-serif"

RUBRIQUES = [
 ('Colloques et congrès', 'Conferences', {'colloque', 'congres', 'conference'}),
 ('Appels à contributions', 'Calls for papers', {'appel'}),
 ('Bourses et mobilités', 'Grants and mobility', {'bourse', 'mobilite'}),
 ('Séminaires, journées d’étude et soutenances', 'Seminars, study days and defences', {'seminaire', 'journee_etude', 'soutenance', 'atelier', 'ecole'}),
 ('Vie du CIAP', 'Council news', {'vie_du_conseil', 'autre'}),
]

def e(s): return html.escape(s or '', quote=True)

def item(ev):
    lieu = ', '.join(x for x in [ev.get('lieu'), ev.get('pays')] if x)
    st = STATUT.get(ev['statut_evenement'], ('', ''))[0]
    ech = (f'<tr><td style="padding:8px 0 0;font:700 12px/1.4 {SANS};color:{ROUGE};letter-spacing:.04em;">'
           f'Date limite : {fdate(ev["echeance"])}</td></tr>') if ev.get('echeance') else ''
    src = ev['sources'][0]['url'] if ev.get('sources') else SITE
    return f'''<tr><td style="padding:20px 0;border-top:1px solid {LINE};">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
   <tr><td style="font:400 13px/1.4 {SANS};color:{MUTED};">{e(fperiode(ev))}{' · ' + e(lieu) if lieu else ''} · <span style="color:{INK};">{e(st)}</span></td></tr>
   <tr><td style="padding:6px 0 4px;font:400 21px/1.3 {SERIF};color:{INK};"><a href="{SITE}/evenements/{ev['id']}.html" style="color:{INK};text-decoration:none;">{ital(e(ev['titre']))}</a></td></tr>
   <tr><td style="font:400 15px/1.55 {SANS};color:{TXT};">{ital(e(ev['organisateur']))}. {ital(e(ev.get('presentation')))}</td></tr>{ech}
   <tr><td style="padding:10px 0 0;font:700 13px/1.4 {SANS};">
     <a href="{SITE}/evenements/{ev['id']}.html" style="color:{INK};text-decoration:underline;">Voir l’annonce</a>
     <span style="color:{LINE};">&nbsp;|&nbsp;</span><a href="{e(src)}" style="color:{MUTED};text-decoration:underline;font-weight:400;">Source originale</a></td></tr>
  </table></td></tr>'''

def rubrique(fr, en, rows):
    return f'''<tr><td style="padding:36px 32px 0;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
   <tr><td style="border-top:2px solid {GRIS};padding:14px 0 2px;font:400 24px/1.2 {SERIF};color:{INK};">{fr}</td></tr>
   <tr><td style="padding:0 0 6px;font:italic 400 14px/1.4 {SERIF};color:{MUTED};" lang="en">{en}</td></tr>
   {''.join(rows)}
  </table></td></tr>'''

def lettre(numero, date, edito=None):
    evs = [x for x in json.loads((R / 'data/evenements.json').read_text(encoding='utf-8'))['evenements'] if x['statut_publication'] == 'publie']
    acts = json.loads((R / 'data/actualites.json').read_text(encoding='utf-8'))['actualites']
    une = next((x for x in sort_ev(evs) if x['statut_evenement'] == 'confirme'), None)
    blocs = ''
    for fr, en, types in RUBRIQUES:
        rows = [item(x) for x in sort_ev(evs) if x['type'] in types and x is not une]
        if fr == 'Vie du CIAP':
            rows += [f'''<tr><td style="padding:20px 0;border-top:1px solid {LINE};font:400 15px/1.55 {SANS};color:{TXT};">
  <span style="font:400 13px {SANS};color:{MUTED};">{fdate(a['date'])}</span><br>
  <a href="{SITE}/{a['lien']}" style="font:400 19px/1.35 {SERIF};color:{INK};text-decoration:none;">{a['titre']}</a><br>{a['resume']}</td></tr>''' for a in acts[:2]]
        if rows: blocs += rubrique(fr, en, rows)
    une_html = ''
    if une:
        une_html = f'''<tr><td style="padding:32px 32px 0;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{GRIS};">
   <tr><td style="padding:26px 26px 6px;font:700 12px/1.4 {SANS};letter-spacing:.14em;text-transform:uppercase;color:{DOUX};">À la une · Highlight</td></tr>
   <tr><td style="padding:0 26px;font:400 26px/1.25 {SERIF};color:#FFFFFF;">{ital(e(une['titre']))}</td></tr>
   <tr><td style="padding:8px 26px 0;font:400 15px/1.55 {SANS};color:#F1F1EF;">{e(fperiode(une))} · {e(une.get('lieu'))}, {e(une.get('pays'))}<br>{e(une.get('presentation'))}</td></tr>
   <tr><td style="padding:18px 26px 26px;"><a href="{SITE}/evenements/{une['id']}.html" style="display:inline-block;background:{ROUGE};color:#FFFFFF;font:700 13px/1 {SANS};letter-spacing:.1em;text-transform:uppercase;text-decoration:none;padding:13px 20px;">Voir l’annonce</a></td></tr>
  </table></td></tr>'''
    edito_html = f'''<tr><td style="padding:28px 32px 0;font:italic 400 18px/1.55 {SERIF};color:{TXT};">{e(edito)}</td></tr>''' if edito else ''
    titre_num = f'Numéro {numero} · {fdate(date)}'
    return f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light"><title>African Philosophy Diffusion — {titre_num}</title></head>
<body style="margin:0;padding:0;background:{PERLE};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">Colloques, appels à contributions, bourses et publications de la philosophie africaine, validés par le CIAP.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{PERLE};">
<tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;background:#FFFFFF;">
 <tr><td style="background:{GRIS};padding:28px 32px 26px;">
   <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
    <td width="76" valign="middle" style="padding-right:16px;"><img src="{SITE}/assets/logo-white.png" width="76" alt="CIAP" style="display:block;border:0;width:76px;height:auto;"></td>
    <td valign="middle">
      <div style="font:400 30px/1.1 {SERIF};color:#FFFFFF;">African Philosophy Diffusion</div>
      <div style="padding-top:8px;font:400 14px/1.45 {SANS};color:{DOUX};">Donner de la visibilité à la philosophie africaine<br><span lang="en" style="color:#EDEDEB;">Making African philosophy visible</span></div>
    </td></tr></table>
 </td></tr>
 <tr><td style="background:{DOUX};padding:10px 32px;font:700 12px/1.4 {SANS};letter-spacing:.08em;color:{INK};">{titre_num.upper()} · ANNONCES VALIDÉES PAR LE CONSEIL INTER-AFRICAIN DE PHILOSOPHIE</td></tr>
 {edito_html}{une_html}{blocs}
 <tr><td style="padding:40px 32px 8px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border:1px solid {LINE};">
   <tr><td style="padding:22px 24px;font:400 15px/1.55 {SANS};color:{TXT};">
    <div style="font:400 20px/1.3 {SERIF};color:{INK};padding-bottom:6px;">Une annonce à faire connaître ?</div>
    Colloque, appel, bourse, soutenance, parution : proposez-la au CIAP, qui la vérifie avant de la publier dans l’agenda et dans la prochaine lettre.
    <div style="padding-top:14px;"><a href="{SITE}/diffusion.html#proposer" style="display:inline-block;background:{ROUGE};color:#FFFFFF;font:700 13px/1 {SANS};letter-spacing:.1em;text-transform:uppercase;text-decoration:none;padding:13px 20px;">Proposer une annonce</a></div>
   </td></tr></table></td></tr>
 <tr><td style="padding:24px 32px 32px;font:400 12.5px/1.6 {SANS};color:{MUTED};">
   Vous recevez cette lettre parce que vous vous êtes inscrit·e à African Philosophy Diffusion sur <a href="{SITE}/diffusion.html" style="color:{MUTED};">ciapphilo.org</a>.
   Inscription gratuite, indépendante de l’adhésion au CIAP ; votre adresse n’est jamais cédée.<br>
   Les informations proviennent des organisateurs et de leurs sources publiques ; vérifiez-les auprès d’eux avant de vous déplacer.<br><br>
   <a href="{{{{LIEN_DESINSCRIPTION}}}}" style="color:{INK};">Se désinscrire</a> · <a href="{SITE}/agenda.html" style="color:{INK};">Agenda complet</a> · <a href="mailto:contact@ciapphilo.org" style="color:{INK};">contact@ciapphilo.org</a><br><br>
   Conseil Inter-Africain de Philosophie (CIAP) · Inter-African Council for Philosophy · fondé à Cotonou en 1973
 </td></tr>
</table></td></tr></table>
</body></html>
'''

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--numero', default='0'); ap.add_argument('--date', default=datetime.date.today().isoformat()); ap.add_argument('--edito')
    a = ap.parse_args()
    out = R / f'lettres/apd-{int(a.numero):03d}.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(lettre(a.numero, a.date, a.edito), encoding='utf-8')
    print(out)
