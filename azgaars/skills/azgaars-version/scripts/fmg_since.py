#!/usr/bin/env python3
"""Ce qui a changé dans FMG depuis une version : paliers de migration et entrées du Changelog.

Usage :
    python fmg_since.py --fmg ".cache/fmg/candidate-<commit>"            # depuis la version du plugin
    python fmg_since.py --fmg ".cache/fmg/<commit>" --from 1.156.0
    python fmg_since.py --fmg CHEMIN --from 1.156.0 --json

Lit dans un clone de FMG :
- les **paliers de migration** de `src/services/io/auto-update.ts` (`isOlderThan("x.y.z")`) plus
  récents que la version de départ : chacun dit ce que FMG convertit à l'ouverture d'une carte
  plus ancienne, donc ce qui a changé dans le format ;
- les **entrées du Changelog** (`docs/wiki/Changelog.md`) des versions plus récentes ;
- la version annoncée par le clone (`package.json`).

Sans `--fmg`, prend le clone épinglé du dépôt de développement, s'il existe. Lecture seule.
Code de retour : 0 ; 2 si le clone est introuvable.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from _common import bootstrap, dev_fmg_dir

bootstrap()

from fmg import SUPPORTED_VERSION  # noqa: E402
from fmg.mapfile import parse_version  # noqa: E402

STEP = re.compile(r'isOlderThan\("(\d+\.\d+\.\d+)"\)')
MIGRATION = re.compile(r"^\s*//\s*v\d+\.\d+\.\d+\b")
ENTRY = re.compile(r"^\*\*\[(\d+\.\d+\.\d+)\]\([^)]*\)\s*-\s*([0-9-]+)\*\*")


def migration_steps(clone: Path, since: tuple) -> list[dict]:
    """Paliers `isOlderThan` plus récents que `since`, avec leur ligne, leur premier commentaire et
    toutes leurs migrations (commentaires `// vX.Y.Z …` du bloc)."""
    path = clone / "src" / "services" / "io" / "auto-update.ts"
    lines = path.read_text(encoding="utf-8").splitlines()
    steps = []
    for number, line in enumerate(lines, 1):
        match = STEP.search(line)
        if not match or parse_version(match.group(1)) <= since:
            continue
        comment = next((lines[k].strip().lstrip("/").strip() for k in range(number, min(number + 4, len(lines)))
                        if lines[k].strip().startswith("//")), "")
        # toutes les migrations du palier : chaque commentaire « // vX.Y.Z … » jusqu'à la fin du bloc
        indent = len(line) - len(line.lstrip())
        comments = []
        for k in range(number, len(lines)):
            text = lines[k]
            if text.strip() == "}" and len(text) - len(text.lstrip()) == indent:
                break
            if MIGRATION.match(text):
                comments.append(text.strip().lstrip("/").strip())
        steps.append({"version": match.group(1), "line": number, "comment": comment, "comments": comments or [comment]})
    return steps


def changelog_entries(clone: Path, since: tuple) -> list[dict]:
    """Entrées du Changelog plus récentes que `since` : version, date, lignes."""
    path = clone / "docs" / "wiki" / "Changelog.md"
    entries, current = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = ENTRY.match(line)
        if match:
            current = None
            if parse_version(match.group(1)) > since:
                current = {"version": match.group(1), "date": match.group(2), "items": []}
                entries.append(current)
        elif current is not None:
            if line.startswith("#"):
                current = None
            elif line.startswith("- "):
                current["items"].append(line[2:].strip())
    return entries


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Changements de FMG depuis une version.")
    parser.add_argument("--fmg", help="clone de FMG à lire (par défaut, le clone épinglé du dépôt)")
    parser.add_argument("--from", dest="since", default=SUPPORTED_VERSION, help=f"version de départ ({SUPPORTED_VERSION})")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    clone = Path(args.fmg) if args.fmg else dev_fmg_dir()
    if clone is None or not (clone / "package.json").is_file():
        print("Clone de FMG introuvable : donne --fmg CHEMIN (python tools/fetch_fmg.py --candidate master).")
        return 2
    since = parse_version(args.since)
    if since is None:
        parser.error(f"version de départ illisible : {args.since}")
    version = json.loads((clone / "package.json").read_text(encoding="utf-8")).get("version", "?")
    steps, entries = migration_steps(clone, since), changelog_entries(clone, since)
    if args.json:
        print(json.dumps({"from": args.since, "clone_version": version, "steps": steps, "changelog": entries},
                         ensure_ascii=False, indent=1))
        return 0
    print(f"FMG du clone : {version} ; changements depuis {args.since}.")
    print(f"\nPaliers de migration (format des sauvegardes) : {len(steps)}")
    for step in steps:
        print(f"  {step['version']} (auto-update.ts:{step['line']}) : {len(step['comments'])} migration(s)")
        for comment in step["comments"]:
            print(f"    - {comment}")
    print(f"\nChangelog : {len(entries)} version(s)")
    for entry in entries:
        print(f"  {entry['version']} ({entry['date']}) :")
        for item in entry["items"]:
            print(f"    - {item}")
    if not steps and not entries:
        print("\nRien de nouveau depuis cette version.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
