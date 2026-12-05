"""Nouvelles du CIAP — la lettre d'information du Conseil (outil Newsletter d'Infomaniak).

python3 tools/nouvelles.py --numero 1 --date 2027-01-15 --mot "Texte du mot du Conseil"
Produit courriels/nouvelles-du-ciap-<numero>.html : mot du Conseil, vie du Conseil (data/actualites.json),
la revue Conséquence, une sélection de l'agenda (annonces validées), puis l'invitation à rejoindre la liste.
"""
import json, argparse, datetime, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'tools'))
from commun import fdate, fperiode, STATUT, TYPES, ital, sort_ev
from gabarit_courriel import e, SITE, GRIS, OCRE, DOUX, PERLE, ROUGE, INK, TXT, MUTED, LINE, SERIF, SANS

def titre_bloc(t):
    return f'<tr><td style="padding:36px 32px 0;"><div style="border-top:2px solid {GRIS};padding-top:14px;font:400 24px/1.2 {SERIF};color:{INK};">{t}</div></td></tr>'

def nouvelles(numero, date, mot=None):
    evs = sort_ev([x for x in json.loads((R / 'data/evenements.json').read_text(encoding='utf-8'))['evenements'] if x['statut_publication'] == 'publie'])
    acts = json.loads((R / 'data/actualites.json').read_text(encoding='utf-8'))['actualites']
    mot_html = (titre_bloc('Le mot du Conseil') + f'<tr><td style="padding:14px 32px 0;font:italic 400 18px/1.6 {SERIF};color:{TXT};">{e(mot)}</td></tr>') if mot else ''
    vie = titre_bloc('Vie du Conseil') + ''.join(f'''<tr><td style="padding:16px 32px 0;"><div style="border-bottom:1px solid {LINE};padding-bottom:16px;">
  <div style="font:400 13px/1.4 {SANS};color:{MUTED};">{fdate(a['date'])} · {a['rubrique']}</div>
  <a href="{SITE}/{a['lien']}" style="display:block;padding:4px 0;font:400 20px/1.3 {SERIF};color:{INK};text-decoration:none;">{a['titre']}</a>
  <div style="font:400 15px/1.55 {SANS};color:{TXT};">{a['resume']}</div></div></td></tr>''' for a in acts[:3])
    revue = titre_bloc('La revue <i>Conséquence</i>') + f'''<tr><td style="padding:16px 32px 0;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
   <td width="120" valign="top" style="padding-right:20px;"><a href="{SITE}/revue.html"><img src="{SITE}/assets/couverture-2026.jpg" width="120" alt="Couverture de Conséquence" style="display:block;border:0;width:120px;height:auto;"></a></td>
   <td valign="top" style="font:400 15px/1.6 {SANS};color:{TXT};">Le numéro spécial de relance, <i>Hommage à Paulin J. Hountondji</i> : seize contributions en français et en anglais. Consultation en ligne gratuite ; articles en libre accès douze mois après la parution.
    <div style="padding-top:12px;"><a href="{SITE}/revue.html" style="color:{INK};font-weight:700;text-decoration:underline;">Voir le sommaire</a></div></td></tr></table></td></tr>'''
    agenda = titre_bloc('À l’agenda') + ''.join(f'''<tr><td style="padding:14px 32px 0;"><div style="border-bottom:1px solid {LINE};padding-bottom:14px;">
  <div style="font:400 13px/1.4 {SANS};color:{MUTED};">{e(fperiode(x))} · {e(', '.join(v for v in [x.get('lieu'), x.get('pays')] if v))} · <span style="color:{INK};">{STATUT[x['statut_evenement']][0]}</span></div>
  <a href="{SITE}/evenements/{x['id']}.html" style="display:block;padding-top:4px;font:400 19px/1.3 {SERIF};color:{INK};text-decoration:none;">{ital(e(x['titre']))}</a></div></td></tr>''' for x in evs[:4]) + \
      f'<tr><td style="padding:14px 32px 0;font:700 13px {SANS};"><a href="{SITE}/agenda.html" style="color:{INK};">Tout l’agenda scientifique</a></td></tr>'
    titre = f'Numéro {numero} · {fdate(date)}'
    return f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light">
<title>Nouvelles du CIAP — {titre}</title></head>
<body style="margin:0;padding:0;background:{PERLE};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">La vie du Conseil Inter-Africain de Philosophie : le Conseil, la revue Conséquence, l’agenda.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{PERLE};"><tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;background:#FFFFFF;">
 <tr><td style="background:#1C1B19;padding:30px 32px 0;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
   <td width="84" valign="middle" style="padding-right:18px;"><img src="{SITE}/assets/logo-white.png" width="84" alt="CIAP" style="display:block;border:0;width:84px;height:auto;"></td>
   <td valign="middle"><div style="font:400 13px/1.4 {SANS};letter-spacing:.14em;text-transform:uppercase;color:{OCRE};">Conseil Inter-Africain de Philosophie</div>
     <div style="font:400 34px/1.1 {SERIF};color:#FFFFFF;padding-top:6px;">Nouvelles <i style="color:{DOUX};">du CIAP</i></div></td></tr></table></td></tr>
 <tr><td style="background:#1C1B19;padding:18px 32px 22px;font:400 13px/1.4 {SANS};color:#CFC9C0;">{titre}</td></tr>
 {mot_html}{vie}{revue}{agenda}
 <tr><td style="padding:40px 32px 8px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{DOUX};"><tr><td style="padding:22px 24px;font:400 15px/1.55 {SANS};color:{INK};">
   <div style="font:400 20px/1.3 {SERIF};padding-bottom:6px;">Recevoir les annonces au fil de l’eau</div>
   Colloques, appels, bourses, soutenances : rejoignez <b>African Philosophy Diffusion</b>, la liste de diffusion du CIAP.
   <div style="padding-top:14px;"><a href="{SITE}/diffusion.html" style="display:inline-block;background:{ROUGE};color:#FFFFFF;font:700 13px/1 {SANS};letter-spacing:.1em;text-transform:uppercase;text-decoration:none;padding:13px 20px;">S’abonner à la liste</a></div>
 </td></tr></table></td></tr>
 <tr><td style="padding:24px 32px 32px;font:400 12.5px/1.6 {SANS};color:{MUTED};">
   Vous recevez les <i>Nouvelles du CIAP</i> parce que vous vous y êtes abonné·e sur <a href="{SITE}" style="color:{MUTED};">ciapphilo.org</a>. Votre adresse n’est jamais cédée.<br><br>
   <a href="{{{{LIEN_DESINSCRIPTION}}}}" style="color:{INK};">Se désinscrire</a> · <a href="mailto:contact@ciapphilo.org" style="color:{INK};">contact@ciapphilo.org</a> · <a href="https://www.facebook.com/profile.php?id=61586312145628" style="color:{INK};">Facebook</a><br><br>
   Conseil Inter-Africain de Philosophie (CIAP) · Inter-African Council for Philosophy · fondé à Cotonou en 1973</td></tr>
</table></td></tr></table></body></html>
'''

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--numero', default='0'); ap.add_argument('--date', default=datetime.date.today().isoformat()); ap.add_argument('--mot')
    a = ap.parse_args(); out = R / f'courriels/nouvelles-du-ciap-{int(a.numero):03d}.html'; out.parent.mkdir(exist_ok=True)
    out.write_text(nouvelles(a.numero, a.date, a.mot), encoding='utf-8'); print(out)
