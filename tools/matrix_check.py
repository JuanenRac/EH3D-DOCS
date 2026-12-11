#!/usr/bin/env python3
# =============================================================================
# EH3D-DOCS - tools/matrix_check.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Checks docs/CAPABILITY_MATRIX.md against the manifests of the repositories that are next to this one.

    python tools/matrix_check.py [--workspace FOLDER]

It fails when:

* a row does not say `Yes`, `No` or `Partly` in "Tested" or in "Run on a machine";
* a row names a repository that is neither next to this one nor in docs/SUITE_MAP.md;
* a row says `Yes` in "Run on a machine" and no repository it names has the evidence `bench` or `field` in its manifest;
* a row says `Yes` in "Tested" and every repository it names says in its manifest that it has no evidence (`none`);
* a repository of the workspace with a manifest is named by no row.

A repository that is not next to this one is not checked against a manifest, and it says how many it could read. Exit code: 0 when all is well, 1 when
something is not, 64 for a wrong use.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "eh3d.project.json"
ANSWERS = ("Yes", "No", "Partly")
MACHINE_EVIDENCE = ("bench", "field")
_NAME = re.compile(r"\b(?:EH3D-[A-Z0-9]+(?:-[A-Z0-9]+)*|ELECTRO-HOBBY-3D-UPDATER)\b")


def rows(text: str) -> list[tuple[int, list[str]]]:
    """The rows of the matrix: (line number, the five cells). A `|` inside backticks does not split a cell."""
    found: list[tuple[int, list[str]]] = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Capability |"):
            continue
        masked = re.sub(r"`[^`]*`", lambda match: match.group(0).replace("|", "\x00"), line.strip())
        found.append((number, [cell.strip().replace("\x00", "|") for cell in masked.strip("|").split("|")]))
    return found


def manifests(workspace: Path) -> dict[str, dict]:
    """The manifest of every repository of the suite in the workspace, by folder name. One that cannot be read is an empty dictionary."""
    found: dict[str, dict] = {}
    for folder in sorted(workspace.iterdir()):
        path = folder / MANIFEST
        if folder.name.startswith("EH3D-") and path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                data = {}
            found[folder.name] = data if isinstance(data, dict) else {}
    return found


def problems(matrix: str, suite_map: str, known: dict[str, dict]) -> list[str]:
    out: list[str] = []
    mapped = set(_NAME.findall(suite_map))
    named: set[str] = set()
    table = rows(matrix)
    if not table:
        return ["the matrix has no rows"]
    for number, cells in table:
        where = f"line {number}"
        if len(cells) != 5:
            out.append(f"{where}: the row has {len(cells)} cells, not 5")
            continue
        _capability, repositories, tested, machine, _notes = cells
        names = _NAME.findall(repositories)
        named.update(names)
        if tested not in ANSWERS or machine not in ANSWERS:
            out.append(f"{where}: Tested and Run on a machine say Yes, No or Partly, not {tested!r} and {machine!r}")
        for name in names:
            if name not in known and name not in mapped and name != "ELECTRO-HOBBY-3D-UPDATER":
                out.append(f"{where}: {name} is not a repository of the suite")
        evidences = [known[name].get("evidence") for name in names if name in known]
        # a claim can only be contradicted when every repository of the row could be read
        if names and len(evidences) == len(names):
            if machine == "Yes" and not any(value in MACHINE_EVIDENCE for value in evidences):
                out.append(f"{where}: it says it ran on a machine, and no repository it names has the evidence bench or field")
            if tested == "Yes" and all(value == "none" for value in evidences):
                out.append(f"{where}: it says it is tested, and every repository it names has no evidence")
    for name in sorted(set(known) - named):
        out.append(f"{name} is in the workspace and no row of the matrix names it")
    return out


class UsageParser(argparse.ArgumentParser):
    def error(self, message: str):
        self.exit(64, f"{self.prog}: error: {message}\n")


def main(argv: list[str] | None = None) -> int:
    parser = UsageParser(description="Check the capability matrix against the manifests of the repositories")
    parser.add_argument("--workspace", default=str(ROOT.parent), help="the folder that holds the repositories (default: the one that holds this one)")
    args = parser.parse_args(argv)
    workspace = Path(args.workspace)
    if not workspace.is_dir():
        parser.error(f"{workspace} is not a folder")
    try:
        matrix = (ROOT / "docs" / "CAPABILITY_MATRIX.md").read_text(encoding="utf-8")
        suite_map = (ROOT / "docs" / "SUITE_MAP.md").read_text(encoding="utf-8")
    except OSError as error:
        print(f"MATRIX_CHECK=FAIL {error}", file=sys.stderr)
        return 1
    known = manifests(workspace)
    found = problems(matrix, suite_map, known)
    for line in found:
        print(line)
    print(f"MATRIX_CHECK={'FAIL' if found else 'PASS'} rows={len(rows(matrix))} manifests={len(known)}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
