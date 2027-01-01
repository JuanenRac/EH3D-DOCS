# =============================================================================
# EH3D-DOCS - tools/test_check_links.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The link check: titles, query strings, %20, root-relative links, exact case and non-UTF-8 files."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("eh3d_check_links", TOOLS / "check_links.py")
LINKS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LINKS)


def check(files: dict[str, bytes]) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for name, data in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_bytes(data)
        old = LINKS.ROOT
        LINKS.ROOT = root
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = LINKS.main()
        finally:
            LINKS.ROOT = old
    return code, out.getvalue()


class LinkTests(unittest.TestCase):
    def test_good_links_with_a_title_a_query_a_space_and_a_root_path_pass(self):
        text = '[a](other.md "title") [b](other.md?x=1#top) [c](my%20file.md) [d](/docs/x.md) [e](<my file.md>)'
        code, out = check({"README.md": text.encode(), "other.md": b"x", "my file.md": b"x", "docs/x.md": b"x"})
        self.assertEqual((code, "LINKS=PASS" in out), (0, True), out)

    def test_a_link_to_a_missing_file_or_to_the_wrong_case_fails(self):
        code, out = check({"README.md": b"[a](missing.md) [b](Other.md)", "other.md": b"x"})
        self.assertEqual(code, 1)
        self.assertIn("missing.md", out)
        self.assertIn("Other.md", out)

    def test_a_tilde_fence_and_build_folders_are_skipped_and_bad_bytes_do_not_crash(self):
        files = {"README.md": b"~~~\n[a](nope.md)\n~~~\n", "node_modules/p/README.md": b"[a](nope.md)", "latin.md": b"caf\xe9 [a](README.md)"}
        code, out = check(files)
        self.assertEqual(code, 0, out)

    def test_a_reference_definition_is_checked_and_a_good_one_passes(self):
        code, out = check({"README.md": b'see [a][1]\n\n[1]: missing.md\n[2]: other.md "title"\n', "other.md": b"x"})
        self.assertEqual(code, 1)
        self.assertIn("missing.md", out)
        self.assertNotIn("other.md", out)
        code, out = check({"README.md": b"[a][1]\n\n[1]: <other.md>\n", "other.md": b"x"})
        self.assertEqual(code, 0, out)

    def test_an_example_inside_a_code_span_is_not_a_link_but_the_text_around_it_is(self):
        code, out = check({"README.md": b"write `[a](nope.md)` like this and read [b](gone.md)"})
        self.assertEqual(code, 1)
        self.assertIn("gone.md", out)
        self.assertNotIn("nope.md", out)

    def test_an_example_in_a_double_backtick_span_is_not_a_link(self):
        code, out = check({"README.md": b"``[a](nope.md)`` and ``a ` b [c](nope.md)``"})
        self.assertEqual(code, 0, out)

    def test_the_build_folders_are_not_entered(self):
        files = {"README.md": b"x", ".venv/lib/a.md": b"[a](nope.md)", "target/doc/a.md": b"[a](nope.md)"}
        code, out = check(files)
        self.assertEqual(code, 0, out)


class MoreLinkTests(unittest.TestCase):
    def broken(self, files: dict[str, str]) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in files.items():
                (Path(tmp) / name).write_text(body, encoding="utf-8")
            old, LINKS.ROOT = LINKS.ROOT, Path(tmp)
            out = io.StringIO()
            try:
                with contextlib.redirect_stdout(out):
                    LINKS.main()
            finally:
                LINKS.ROOT = old
            return out.getvalue()

    def test_html_links_pictures_and_the_outer_link_of_a_linked_picture_are_read(self) -> None:
        found = self.broken({"a.md": '<a href="no-a.md">x</a>\n<img width="3" src="no-b.svg">\n[![p](ok.svg)](no-c.md)\n', "ok.svg": "<svg/>"})
        for name in ("no-a.md", "no-b.svg", "no-c.md"):
            self.assertIn(name, found)
        self.assertNotIn("ok.svg", found)

    def test_an_anchor_that_no_heading_makes_is_broken(self) -> None:
        target = "# Top\n## 🚦 Project status\n## 🛠️ Build `it` [now](a.md)\n## Twice\n## Twice\n<a id=\"own\"></a>\n```\n# not a heading\n```\n"
        good = "[a](b.md#top) [b](b.md#-project-status) [c](b.md#️-build-it-now) [d](b.md#twice-1) [e](b.md#own) [f](#here)\n# Here\n"
        self.assertIn("LINKS=PASS", self.broken({"a.md": good, "b.md": target}))
        bad = self.broken({"a.md": "[a](b.md#nothing) [b](#missing) [c](b.md#not-a-heading)\n", "b.md": target})
        for anchor in ("#nothing", "#missing", "#not-a-heading"):
            self.assertIn(anchor, bad)


if __name__ == "__main__":
    unittest.main()
