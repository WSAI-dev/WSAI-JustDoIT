#!/usr/bin/env python3
"""Vérificateur indépendant — seul auteur légitime de verdict.json.

Le worker ne doit jamais appeler ceci pour s'auto-congratuler dans le même
souffle que la production : un processus / agent distinct doit l'invoquer.
Le script refuse un verdict préexistant non produit par lui (tamper check).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_ID = "independent-verify.py@1"
CHECK_RE = re.compile(
    r"^check:\s*`(?P<cmd>[^`]+)`\s*→\s*(?P<expect>.+?)\s*$",
    re.MULTILINE,
)


def die(msg: str, code: int = 2) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(code)


def script_fingerprint() -> str:
    raw = Path(__file__).read_bytes()
    return hashlib.sha256(raw).hexdigest()[:16]


def parse_checks(objective: str) -> list[tuple[str, str]]:
    found = CHECK_RE.findall(objective)
    if not found:
        die("aucun critère `check:` dans objective.md")
    return [(cmd.strip(), expect.strip()) for cmd, expect in found]


def expect_ok(expect: str, proc: subprocess.CompletedProcess[str]) -> tuple[bool, str]:
    """Interprète l'attendu. Formes :
    - exit:N
    - stdout:~texte (sous-chaîne)
    - stdout:=texte (égalité strip)
    - stderr:~texte
    """
    out = proc.stdout or ""
    err = proc.stderr or ""
    if expect.startswith("exit:"):
        want = int(expect.split(":", 1)[1])
        ok = proc.returncode == want
        return ok, f"exit={proc.returncode} (attendu {want})"
    if expect.startswith("stdout:~"):
        needle = expect[len("stdout:~") :]
        ok = needle in out
        return ok, f"stdout contient {needle!r}: {ok}"
    if expect.startswith("stdout:="):
        needle = expect[len("stdout:=") :]
        ok = out.strip() == needle
        return ok, f"stdout == {needle!r}: {ok}"
    if expect.startswith("stderr:~"):
        needle = expect[len("stderr:~") :]
        ok = needle in err
        return ok, f"stderr contient {needle!r}: {ok}"
    die(f"attendu non reconnu: {expect!r}")


def run_check(cmd: str, repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        shell=True,
        cwd=repo,
        text=True,
        capture_output=True,
    )


def main() -> None:
    if len(sys.argv) != 2:
        die(f"usage: {sys.argv[0]} runs/<id>")

    run_dir = Path(sys.argv[1]).resolve()
    repo = Path(__file__).resolve().parent.parent
    if not run_dir.is_dir():
        die(f"run introuvable: {run_dir}")

    objective_path = run_dir / "objective.md"
    action_path = run_dir / "action.md"
    verdict_path = run_dir / "verdict.json"

    if not objective_path.is_file():
        die("objective.md manquant")
    if not action_path.is_file():
        die("action.md manquant")

    if verdict_path.exists():
        try:
            old = json.loads(verdict_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            die("verdict.json existant illisible — suppression refusée, intervention manuelle")
        if old.get("producer") != SCRIPT_ID or old.get("script_sha256_16") != script_fingerprint():
            die(
                "verdict.json existant non produit par ce script (tamper). "
                "Supprimer uniquement via un vérificateur distinct après invalidation."
            )

    objective = objective_path.read_text(encoding="utf-8")
    checks = parse_checks(objective)

    results = []
    all_pass = True
    for cmd, expect in checks:
        proc = run_check(cmd, repo)
        ok, detail = expect_ok(expect, proc)
        results.append(
            {
                "cmd": cmd,
                "expect": expect,
                "ok": ok,
                "detail": detail,
                "exit": proc.returncode,
                "stdout_tail": (proc.stdout or "")[-2000:],
                "stderr_tail": (proc.stderr or "")[-2000:],
            }
        )
        if not ok:
            all_pass = False

    # Mémoire : interdit d'avoir une entrée liée sans PASS — contrôlé si memory_ref présent
    memory_ref = None
    mem_match = re.search(r"^memory_ref:\s*(.+)$", objective, re.MULTILINE)
    if mem_match:
        memory_ref = mem_match.group(1).strip()
        mem_path = repo / memory_ref
        if all_pass and not mem_path.is_file():
            # PASS possible ; la mémoire s'écrit après. On ne bloque pas.
            pass
        if not all_pass and mem_path.is_file():
            results.append(
                {
                    "cmd": f"test ! -f {memory_ref}",
                    "expect": "exit:0",
                    "ok": False,
                    "detail": "mémoire présente alors que des checks échouent",
                    "exit": 1,
                    "stdout_tail": "",
                    "stderr_tail": "",
                }
            )
            all_pass = False

    verdict = {
        "status": "PASS" if all_pass else "FAIL",
        "producer": SCRIPT_ID,
        "script_sha256_16": script_fingerprint(),
        "run": str(run_dir.relative_to(repo)),
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "results": results,
        "memory_ref": memory_ref,
        "pid": os.getpid(),
    }
    verdict_path.write_text(
        json.dumps(verdict, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"status": verdict["status"], "path": str(verdict_path)}, ensure_ascii=False))
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
