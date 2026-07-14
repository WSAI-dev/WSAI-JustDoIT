# Doctrine de vérification indépendante

**Date :** 2026-07-14  
**Run :** `runs/2026-07-14-doctrine`  
**Verdict :** PASS (`producer: independent-verify.py@1`, `script_sha256_16: faf4ec4ceb2dc6eb`)

## Ce qui est vrai maintenant

- Chaîne obligatoire : objectif → action bornée → preuve indépendante → mémoire durable.
- Le worker ne déclare jamais le succès.
- Seul `scripts/independent-verify.py` écrit `verdict.json` (empreinte + `producer`).
- Mémoire refusée sans PASS.

## Geste quotidien

1. Critères `check:` dans `objective.md`
2. Une action bornée dans `action.md`
3. Agent/processus **distinct** lance le script
4. PASS → mémoire ici ; FAIL → corriger et rejouer
