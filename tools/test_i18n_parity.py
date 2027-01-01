#!/usr/bin/env python3
# =============================================================================
# EH3D-DOCS - tools/test_i18n_parity.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Tests of tools/i18n_parity.py and of the glossary of translations."""
from __future__ import annotations

import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

import i18n_parity

GOOD = ["Open the file {0}", "Abrir el fichero {0}", "Datei {0} öffnen", "Ouvrir le fichier {0}", "Apri il file {0}",
        "ファイル {0} を開く", "打开文件 {0}", "Abrir o ficheiro {0}"]


def table(rows: list[list[str]]) -> str:
    return "const T: &[[&str; 8]] = &[\n" + "".join("    " + json.dumps(row, ensure_ascii=False) + ",\n" for row in rows) + "];\n"


class Parity(unittest.TestCase):
    def findings(self, files: dict[str, str], settings: i18n_parity.Settings = i18n_parity.Settings(min_words=2)) -> list[i18n_parity.Finding]:
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder) / "EH3D-TOY"
            for name, text in files.items():
                path = repo / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            return i18n_parity.check_repository(repo, settings)

    def kinds(self, files: dict[str, str]) -> list[str]:
        return [finding.kind for finding in self.findings(files)]

    def test_a_complete_table_passes(self):
        self.assertEqual(self.findings({"src/lang.rs": table([GOOD])}), [])

    def test_empty_marker_and_english_are_found_in_a_row(self):
        for column, value, kind in ((6, " ", "empty"), (5, "ファイルを開く", "markers"), (1, GOOD[0], "untranslated")):
            row = list(GOOD)
            row[column] = value
            self.assertEqual(self.kinds({"src/lang.rs": table([row])}), [kind], value)

    def test_a_named_marker_written_twice_is_accepted_and_a_positional_one_is_not(self):
        self.assertEqual(i18n_parity.markers("{1} from {1}"), i18n_parity.markers("{1}"))
        self.assertNotEqual(i18n_parity.markers("{} and {}"), i18n_parity.markers("{}"))

    def test_the_test_module_of_rust_is_not_read(self):
        bad = list(GOOD)
        bad[2] = ""
        source = table([GOOD]) + "#[cfg(test)]\nmod tests {\n" + table([bad]) + "}\n"
        self.assertEqual(self.findings({"src/lang.rs": source}), [])

    def test_a_row_of_seven_is_missing_a_column_in_cpp_only(self):
        row = json.dumps(GOOD[:7], ensure_ascii=False)
        self.assertEqual(self.kinds({"core/text.hpp": "const char* const kA[8] = {" + row[1:-1] + "};\n"}), ["missing"])
        self.assertEqual(self.kinds({"src/words.rs": f"fn f() {{ say({row}) }}\n"}), [])

    def test_a_match_on_the_language_lacks_a_marker(self):
        source = 'fn w(l: Lang) -> &str { match l { Lang::En => "Line {0}", Lang::Es => "Línea", Lang::De => "Zeile {0}" } }\n'
        self.assertIn("markers", self.kinds({"src/w.rs": source}))

    def test_the_files_of_each_language_need_the_same_keys(self):
        files = {f"i18n/{lang}.json": json.dumps({"a b": f"{lang} one {{n}}"}) for lang in i18n_parity.LANGS if lang != "es"}
        self.assertEqual(self.findings(files), [], "the key is the Spanish sentence, so there is no es.json")
        files["i18n/fr.json"] = "{}"
        found = self.findings(files)
        self.assertEqual([(finding.kind, finding.detail) for finding in found], [("missing", "fr")])

    def test_a_json_object_and_a_python_dictionary_lack_a_language(self):
        partial = {lang: f"word {lang}" for lang in i18n_parity.LANGS if lang != "ja"}
        self.assertEqual(self.kinds({"data.json": json.dumps({"desc": partial})}), ["missing"])
        self.assertEqual(self.kinds({"src/t.py": f"T = {{'k': {partial!r}}}\n"}), ["missing"])

    def test_a_list_of_allowed_words_and_the_option_of_ignoring(self):
        row = list(GOOD)
        row[1] = GOOD[0]
        files = {"src/lang.rs": table([row])}
        self.assertEqual(self.findings(files, i18n_parity.Settings(min_words=2, same_allowed=frozenset({GOOD[0]}))), [])
        self.assertEqual(self.findings(files, i18n_parity.Settings(min_words=2, ignore=(re.compile("lang\\.rs"),))), [])

    def test_the_command_ends_with_one_for_a_finding_and_zero_without(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "EH3D-TOY" / "src" / "lang.rs"
            source.parent.mkdir(parents=True)
            for row, code in ((GOOD, 0), (GOOD[:6] + ["", GOOD[7]], 1)):
                source.write_text(table([row]), encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(i18n_parity.main(["--workspace", folder]), code)


class Glossary(unittest.TestCase):
    def test_every_term_has_its_eight_languages_and_no_term_is_twice(self):
        text = (i18n_parity.ROOT / "docs" / "TRANSLATION_GLOSSARY.md").read_text(encoding="utf-8")
        rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in text.splitlines() if line.startswith("|") and not line.startswith("|---")]
        self.assertEqual(rows[0], list(i18n_parity.LANGS))
        self.assertGreater(len(rows), 40)
        for row in rows[1:]:
            self.assertEqual(len(row), 8, row)
            self.assertTrue(all(row), row)
        english = [row[0] for row in rows[1:]]
        self.assertEqual(len(english), len(set(english)))


class NothingLookedAtTests(unittest.TestCase):
    def test_a_workspace_without_a_repository_is_a_wrong_use(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as stop:
                i18n_parity.main(["--workspace", tmp])
            self.assertEqual(stop.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
