# Doctrine (invariante)

```
objectif → action bornée → preuve indépendante → mémoire durable
```

## Loi

L'agent ne peut **jamais** s'auto-certifier.

Celui qui produit (worker) n'a **jamais** le droit de déclarer sa propre tâche réussie.
Seule une **vérification indépendante** décide (PASS / FAIL).

## Chaîne obligatoire

| Étape | Qui | Livrable | Interdit |
|-------|-----|----------|----------|
| 1. Objectif | Quiconque cadre le travail | Critères machine-vérifiables | Adjectifs (« bonne qualité ») |
| 2. Action bornée | Worker | Diff + traces d'exécution | Élargir le scope sans nouvel objectif |
| 3. Preuve indépendante | Vérificateur ≠ worker | `verdict.json` produit **uniquement** par `scripts/independent-verify.py` | Worker écrit ou édite le verdict |
| 4. Mémoire durable | Après PASS seulement | Entrée dans `docs/memory/` | Mémoire sans verdict PASS |

## Séparation des rôles

- **Worker** : exécute l'action bornée, dépose les preuves brutes, **ne tranche pas**.
- **Vérificateur** : rejoue les critères à froid (processus / agent / script distinct), écrit le verdict.
- **Mémoire** : n'existe qu'après PASS. Un FAIL est un ordre de marche, pas une conclusion.

## Critère de vérité

Un critère vérifiable par une machine vaut mille adjectifs.
Pas de « ça devrait marcher ». Pas de « je suis confiant ». La commande, la sortie, le code de sortie.
