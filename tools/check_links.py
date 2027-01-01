#!/usr/bin/env python3
# =============================================================================
# EH3D-DOCS - tools/check_links.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Every relative link of every Markdown file must point at a file that exists. Prints LINKS=PASS or FAIL with the broken ones.
Inline links (also the outer one of a linked picture), `href` and `src` of HTML, reference definitions (`[a]: x.md`) and links with a title, a query or `%20` are read,
and an anchor on a Markdown file must be a heading or an `id` of it; fenced blocks (``` and ~~~) and `code spans` are not read."""
from __future__ import annotations

import os
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)")  # from the `](`, so the outer link of a linked picture is seen too
HTML_LINK = re.compile(r"""<(?:a|img|source)\b[^>]*?\s(?:href|src|srcset)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.*?)(?:\s+#+)?\s*$")
HTML_HEADING = re.compile(r"<h[1-6][^>]*>(.*?)</h[1-6]>", re.IGNORECASE)
HTML_ID = re.compile(r"""<[a-z][^>]*?\s(?:id|name)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*$")
CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1")
SKIP_FOLDERS = {".git", ".venv", "venv", "node_modules", "target", "build", "dist", "__pycache__"}


def exists_exactly(base: Path, target: str) -> bool:
    """The target exists with the exact case of every part (Windows would accept `readme.md`, the Linux CI would not). An absolute link (`/docs/x.md`) is read from the root of the repository."""
    clean = unquote(target.split("#")[0].split("?")[0])
    if not clean:
        return True
    start = ROOT if clean.startswith("/") else base
    current = start
    for part in [p for p in clean.replace("\\", "/").split("/") if p]:
        if part == ".":
            continue
        if part == "..":
            current = current.parent
            continue
        try:
            names = os.listdir(current)
        except OSError:
            return False
        if part not in names:
            return False
        current = current / part
    return current.exists()


def markdown_files() -> list[Path]:
    """Every Markdown file below the root; the build and tool folders are not entered at all."""
    found: list[Path] = []
    for folder, dirs, names in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_FOLDERS)
        found.extend(Path(folder) / name for name in names if name.endswith(".md"))
    return sorted(found)


def plain_anchor(text: str) -> str:
    """An anchor without the invisible marks of an emoji, which people copy in some links and not in others."""
    return unquote(text).lower().replace("\ufe0f", "").replace("\ufe0e", "").replace("\u200d", "")


def slug(title: str) -> str:
    """The anchor GitHub gives to a heading."""
    text = re.sub(r"<[^>]+>", "", title)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text).strip().lower()
    return "".join(c for c in text if c in "- _" or unicodedata.category(c)[0] in "LMN").replace(" ", "-")


def anchors_of(path: Path) -> set[str]:
    found: set[str] = set()
    seen: dict[str, int] = {}
    fenced = False
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if fenced:
            continue
        found.update(HTML_ID.findall(line))
        heading = HEADING.match(line)
        for title in ([heading.group(1)] if heading else HTML_HEADING.findall(line)):
            name = slug(title)
            number = seen.get(name, 0)
            seen[name] = number + 1
            found.add(f"{name}-{number}" if number else name)
    return {plain_anchor(item) for item in found}


def anchor_exists(source: Path, target: str) -> bool:
    """False only for an anchor on a Markdown file that no heading and no id of that file makes."""
    file, _, fragment = target.partition("#")
    clean = unquote(file.split("?")[0])
    other = source if not clean else (ROOT / clean.lstrip("/") if clean.startswith("/") else source.parent / clean)
    if not fragment or other.suffix.lower() != ".md" or fragment == "top":  # `#top` is the top of any page
        return True
    return plain_anchor(fragment) in anchors_of(other)


def targets_in(line: str) -> list[str]:
    """The link targets of one line: the inline ones `[a](x.md)` outside a `code span`, and a reference definition `[a]: x.md`."""
    reference = REFERENCE.match(line)
    if reference:
        return [reference.group(1)]
    bare = CODE_SPAN.sub("", line)
    return LINK.findall(bare) + HTML_LINK.findall(bare)


def main() -> int:
    broken = []
    for path in markdown_files():
        fenced = False
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if line.lstrip().startswith(("```", "~~~")):
                fenced = not fenced
                continue
            if fenced:
                continue
            for target in targets_in(line):
                if target.startswith(("http://", "https://", "mailto:", "data:")):
                    continue
                if not exists_exactly(path.parent, target) or not anchor_exists(path, target):
                    broken.append(f"{path.relative_to(ROOT).as_posix()}:{number}: {target}")
    for item in broken:
        print("BROKEN", item)
    print("LINKS=" + ("FAIL" if broken else "PASS"))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
