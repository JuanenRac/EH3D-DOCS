#!/usr/bin/env python3
# =============================================================================
# EH3D-DOCS - tools/test_guides.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Every guide and tutorial exists in the eight languages, with the same code blocks (but for `--lang`), headings and table rows, and a translated page links to pages of its own language."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUFFIXES = ("spa", "deu", "fra", "ita", "jpn", "zho", "por")
FOLDERS = ("docs/guides", "docs/tutorials")
TRANSLATED = re.compile(r"_(?:" + "|".join(SUFFIXES) + r")$")
# the closing fence has to stand at the start of a line, as the opening one does
FENCE = re.compile(r"^ {0,3}```.*?^ {0,3}```[ \t]*$", re.MULTILINE | re.DOTALL)
LANGUAGE = re.compile(r"--lang (?:en|es|de|fr|it|ja|zh|pt)\b")
LINK = re.compile(r"\]\(([^)\s#]+\.md)(?:#[^)]*)?\)")


def text_of(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def english_pages() -> list[Path]:
    return sorted(p for folder in FOLDERS for p in (ROOT / folder).glob("*.md") if not TRANSLATED.search(p.stem))


def translation(page: Path, suffix: str) -> Path:
    return page.with_name(f"{page.stem}_{suffix}.md")


def code_blocks(text: str) -> list[str]:
    """The fenced blocks; the value of `--lang` is the one thing that follows the language of the page."""
    return [LANGUAGE.sub("--lang LANG", block) for block in FENCE.findall(text)]


def shape(text: str) -> tuple[list[str], int]:
    """The levels of the headings and the number of table rows, outside the code blocks."""
    prose = FENCE.sub("", text)
    return re.findall(r"^(#{1,6}) ", prose, re.MULTILINE), len(re.findall(r"^\|", prose, re.MULTILINE))


class GuidesInEightLanguages(unittest.TestCase):
    def test_there_are_guides_to_check(self):
        names = {p.relative_to(ROOT).as_posix() for p in english_pages()}
        self.assertIn("docs/guides/README.md", names)
        self.assertIn("docs/tutorials/TUTORIAL_SERVER_ON_CM5.md", names)

    def test_every_page_exists_in_the_eight_languages(self):
        missing = [translation(p, s).relative_to(ROOT).as_posix() for p in english_pages() for s in SUFFIXES if not translation(p, s).is_file()]
        self.assertEqual(missing, [])

    def test_no_translation_is_left_without_its_english_page(self):
        orphans = [p.relative_to(ROOT).as_posix() for folder in FOLDERS for p in (ROOT / folder).glob("*.md")
                   if TRANSLATED.search(p.stem) and not p.with_name(TRANSLATED.sub("", p.stem) + ".md").is_file()]
        self.assertEqual(orphans, [])

    def test_the_code_blocks_are_the_same(self):
        for page in english_pages():
            blocks = code_blocks(text_of(page))
            for suffix in SUFFIXES:
                with self.subTest(page=translation(page, suffix).name):
                    self.assertEqual(code_blocks(text_of(translation(page, suffix))), blocks)

    def test_the_headings_and_table_rows_are_the_same(self):
        for page in english_pages():
            expected = shape(text_of(page))
            for suffix in SUFFIXES:
                with self.subTest(page=translation(page, suffix).name):
                    self.assertEqual(shape(text_of(translation(page, suffix))), expected)

    def test_a_translated_page_links_to_its_own_language(self):
        """The line of languages and the table of the index of the tutorials name every language; any other link stays in the language of the page."""
        folders = [(ROOT / f).resolve() for f in FOLDERS]
        for page in english_pages():
            for suffix in SUFFIXES:
                path = translation(page, suffix)
                wrong = []
                for line in FENCE.sub("", text_of(path)).splitlines():
                    if line.startswith("[English](") or "[en](" in line:
                        continue
                    for target in LINK.findall(line):
                        if target.startswith("http"):
                            continue
                        linked = (path.parent / target).resolve()
                        if linked.parent in folders and not linked.stem.endswith("_" + suffix):
                            wrong.append(target)
                with self.subTest(page=path.name):
                    self.assertEqual(wrong, [])


class PhoneStopTests(unittest.TestCase):
    def test_no_guide_says_that_only_an_operator_can_stop_a_machine_from_the_phone(self) -> None:
        docs = Path(__file__).resolve().parents[1] / "docs"
        guides = sorted((docs / "guides").glob("SERVER_AND_CLIENTS*.md"))
        self.assertEqual(len(guides), 8)
        for guide in guides:
            bullet = next(line for line in guide.read_text(encoding="utf-8").splitlines() if line.startswith("* **EH3D-ANDROID-CONTROL**"))
            self.assertNotIn("operator", bullet, guide.name)
        self.assertNotIn("operators only", (docs / "SUITE_MAP.md").read_text(encoding="utf-8"))
        self.assertIn("offer the stop to every login too", (docs / "guides" / "SERVER_AND_CLIENTS.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
