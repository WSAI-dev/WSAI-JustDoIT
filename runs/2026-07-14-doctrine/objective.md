# Run : ancrage de la doctrine

## Objectif

La doctrine de vérification indépendante est ancrée dans le dépôt et machine-vérifiable.

memory_ref: docs/memory/2026-07-14-doctrine-verification-independante.md

## Critères (rejoués à froid)

check: `test -f DOCTRINE.md` → exit:0
check: `test -f AGENTS.md` → exit:0
check: `test -f scripts/independent-verify.py` → exit:0
check: `grep -q 'preuve indépendante' DOCTRINE.md` → exit:0
check: `grep -q 'jamais' DOCTRINE.md` → exit:0
check: `grep -q 's.auto-certifier\|sauto-certifier\|auto-certifier' DOCTRINE.md` → exit:0
check: `grep -q 'independent-verify.py' AGENTS.md` → exit:0
check: `python3 -c "import ast; ast.parse(open('scripts/independent-verify.py').read())"` → exit:0
check: `python3 -c "from pathlib import Path; t=Path('scripts/independent-verify.py').read_text(); assert 'SCRIPT_ID' in t and 'verdict.json' in t"` → exit:0
