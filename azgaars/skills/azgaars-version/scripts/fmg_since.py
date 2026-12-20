#!/usr/bin/env python3
"""Ce qui a changé dans FMG depuis une version : paliers de migration et entrées du Changelog.

Usage :
    python fmg_since.py --fmg ".cache/fmg/candidate-<commit>"            # depuis la version du plugin
    python fmg_since.py --fmg ".cache/fmg/<commit>" --from 1.156.0
    python fmg_since.py --fmg CHEMIN --from 1.156.0 --json

Lit dans un clone de FMG :
- les **paliers de migration** (`isOlderThan("x.y.z")`) plus récents que la version de départ, dans
  `src/services/migrations/map-update.ts` et `options-update.ts` (jusqu'à la 1.159.0 :
  `src/services/io/auto-update.ts`) : chacun dit ce que FMG convertit à l'ouverture d'une carte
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
CALL = re.compile(r"\bthis\.(\w+)\(")
MIGRATION_FILES = ("src/services/io/auto-update.ts", "src/services/migrations/map-update.ts",
                   "src/services/migrations/options-update.ts")
ENTRY = re.compile(r"^\*\*\[(\d+\.\d+\.\d+)\]\([^)]*\)\s*-\s*([0-9-]+)\*\*")


def _block_comments(lines: list[str], start: int) -> list[str]:
    """Commentaires « // vX.Y.Z … » du bloc ouvert à la ligne d'indice `start`, jusqu'à son accolade."""
    indent = len(lines[start]) - len(lines[start].lstrip())
    found = []
    for text in lines[start + 1:]:
        if text.strip() == "}" and len(text) - len(text.lstrip()) == indent:
            break
        if MIGRATION.match(text):
            found.append(text.strip().lstrip("/").strip())
    return found


def migration_steps(clone: Path, since: tuple) -> list[dict]:
    """Paliers `isOlderThan` plus récents que `since`, avec leur fichier, leur ligne et toutes leurs
    migrations. Depuis la 1.160.0, un palier appelle une méthode (`this.v1_163_0()`) : ses
    commentaires sont lus dans cette méthode."""
    paths = [clone / name for name in MIGRATION_FILES if (clone / name).is_file()]
    if not paths:
        raise FileNotFoundError("aucun fichier de migration connu dans ce clone : " + ", ".join(MIGRATION_FILES))
    steps = []
    for path in paths:
        lines = path.read_text(encoding="utf-8").splitlines()
        for index, line in enumerate(lines):
            match = STEP.search(line)
            if not match or parse_version(match.group(1)) <= since:
                continue
            call = CALL.search(line[match.end():])
            if call:  # la méthode appelée, là où elle est définie
                head = re.compile(rf"^\s+(?:private |async )*{call.group(1)}\(.*\{{\s*$")
                start = next((k for k, text in enumerate(lines) if head.match(text)), index)
                before = lines[start - 1].strip()
                comments = [before.strip("/* ")] if before.startswith(("//", "/**")) else []
                comments += _block_comments(lines, start)
                if not comments:  # pas de « // vX.Y.Z » : le premier commentaire de la méthode
                    inside = (text.strip() for text in lines[start + 1:start + 12])
                    comments = [text.strip("/ ") for text in inside if text.startswith("//")][:1]
            elif line.rstrip().endswith("{"):
                comments = _block_comments(lines, index)
            else:
                comments = [line.split("//", 1)[1].strip()] if "//" in line else []
            steps.append({"version": match.group(1), "file": path.name, "line": index + 1,
                          "comments": comments or [line.strip()]})
    return sorted(steps, key=lambda step: parse_version(step["version"]))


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
    try:
        steps, entries = migration_steps(clone, since), changelog_entries(clone, since)
    except FileNotFoundError as error:
        print(f"ERREUR : {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"from": args.since, "clone_version": version, "steps": steps, "changelog": entries},
                         ensure_ascii=False, indent=1))
        return 0
    print(f"FMG du clone : {version} ; changements depuis {args.since}.")
    print(f"\nPaliers de migration (format des sauvegardes) : {len(steps)}")
    for step in steps:
        print(f"  {step['version']} ({step['file']}:{step['line']}) : {len(step['comments'])} migration(s)")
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
