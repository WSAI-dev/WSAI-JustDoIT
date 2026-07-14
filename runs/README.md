# Run template

```
runs/<id>/
  objective.md   # critères check: `cmd` → expect
  action.md      # ce que le worker a borné et fait
  artifacts/     # optionnel — sorties brutes du worker (non créditées comme preuve)
  verdict.json   # UNIQUEMENT via scripts/independent-verify.py
```

Après `PASS` seulement : `docs/memory/<date>-<sujet>.md`.
