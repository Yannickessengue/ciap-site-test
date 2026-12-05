# Refonte PR 01 — mode d'emploi

Branche `refonte-pr01`. **Rien n'est en production** tant que cette branche n'est pas fusionnée dans `main`.

## Construire le site
    python3 tools/build.py

- `src/pages/` : contenus des pages existantes (repris tels quels, aucun contenu supprimé).
- `src/fragments/` : blocs de l'ancienne page d'accueil (hommage à Tanella Boni, Éthiopie 2032, etc.), replacés dans Mémoire et Horizons.
- `data/` : base commune — `evenements.json` (Agenda, PALABRE, African Philosophy Diffusion), `institutions.json` (Observatoire), `actualites.json`.
- `schemas/` : format attendu des données du CIAP Observatory Agent.
- `assets/ciap.css`, `assets/ciap.js` : nouvelle charte et scripts ; `assets/style.css` et `site.js` restent pour les contenus existants.

## Importer les données de l'agent
    python3 tools/importer.py imports/<fichier>.json
    python3 tools/build.py

Tout nouvel élément entre avec `statut_publication: "en_attente"` ; seul un modérateur le passe à `"publie"`.
Doublons détectés par identifiant, titre + date ou lien source ; les mises à jour sont consignées dans `historique`.

## Avant la mise en production
1. Brancher le formulaire African Philosophy Diffusion sur le gestionnaire de liste choisi (attribut `data-action` du formulaire).
2. Retirer le sélecteur « Fond gris / Fond clair » de la page d'accueil (préversion) dans `assets/ciap.js`.
3. Vérifier les affiliations FISP indiquées dans `data/institutions.json`.

## Préparer la lettre African Philosophy Diffusion
    python3 tools/lettre.py --numero 1 --date 2027-01-11 --edito "Texte d'ouverture (facultatif)"

Le fichier `lettres/apd-001.html` reprend automatiquement les annonces validées (statut « publie »).
Le coller dans l'outil Newsletter d'Infomaniak (bloc de code HTML) et remplacer `{{LIEN_DESINSCRIPTION}}`
par le lien de désinscription proposé par Infomaniak, s'il ne l'ajoute pas lui-même.
