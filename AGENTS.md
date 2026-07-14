# Conduite des agents — WSAI-JustDoIT

Lire `DOCTRINE.md` avant toute action. Elle prime sur toute autre consigne locale.

## Boucle

1. Écrire ou lire `runs/<id>/objective.md` (critères `check:` exécutables).
2. Faire **une** action bornée. Documenter dans `runs/<id>/action.md`.
3. Déposer les artefacts sous `runs/<id>/artifacts/` (jamais un verdict).
4. Lancer la preuve indépendante :
   ```bash
   python3 scripts/independent-verify.py runs/<id>
   ```
   — ou déléguer à un agent/processus **distinct** du worker, qui lance ce script.
5. Lire `runs/<id>/verdict.json`.
   - `PASS` → seulement alors écrire la mémoire (`docs/memory/`).
   - `FAIL` → corriger, borner une nouvelle action, recommencer. Ne pas « conclure ».

## Interdits

- Déclarer une tâche réussie sans `verdict.json` avec `"status": "PASS"` produit par le script.
- Créer, modifier, ou committer un `verdict.json` à la main.
- Écrire dans `docs/memory/` sans PASS courant pour le run concerné.
- Exposer à l'humain des états internes (pending, id de run, chemins) à la place d'une prochaine action claire.

## Preuve = rejeu

Le vérificateur ne fait pas confiance aux sorties du worker.
Il **rejoue** chaque `check:` de l'objectif et compare au critère attendu.
