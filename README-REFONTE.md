# Intégration PR 01

## Deux services distincts
- **African Philosophy Diffusion** : liste de diffusion, une annonce validée par courriel (modèle Émetis).
      python3 tools/annonce.py <identifiant>    -> courriels/apd-<identifiant>.txt et .html
- **Nouvelles du CIAP** : lettre d'information du Conseil (outil Newsletter d'Infomaniak).
      python3 tools/nouvelles.py --numero 1 --date 2027-01-15 --mot "…"   -> courriels/nouvelles-du-ciap-001.html
Remplacer `{{LIEN_DESINSCRIPTION}}` par le lien fourni par l'outil d'envoi.
