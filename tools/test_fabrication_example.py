#!/usr/bin/env python3
# =============================================================================
# EH3D-DOCS - tools/test_fabrication_example.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The invented example of the fabrication tutorial: its packages hold the files of its folders, its records agree with each
other and no secret is in it. With EH3D_SPEC_DIR the validator of EH3D-SPEC reads the packages; with EH3D_PROJECT_TOOL the
whole flow of the tutorial is run again."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import fabrication_example as fab

EXAMPLE = fab.EXAMPLE
TUTORIAL = fab.ROOT / "docs" / "tutorials" / "TUTORIAL_FABRICATION.md"


def entries(name: str) -> dict[str, bytes]:
    with zipfile.ZipFile(EXAMPLE / name) as archive:
        return {entry: archive.read(entry) for entry in archive.namelist()}


def files_of(branch: str) -> dict[str, bytes]:
    base = EXAMPLE / branch
    return {f"{branch}/{p.relative_to(base).as_posix()}": p.read_bytes() for p in base.rglob("*") if p.is_file()}


def record(branch: str) -> dict:
    return json.loads((EXAMPLE / branch / f"{branch}.json").read_text(encoding="utf-8"))


class ThePackages(unittest.TestCase):
    def test_the_project_holds_the_files_of_the_folders_byte_for_byte(self):
        held = entries("panel.eh3d")
        for branch in fab.BRANCHES:
            for name, data in files_of(branch).items():
                with self.subTest(file=name):
                    self.assertEqual(held.get(name), data)

    def test_the_package_for_the_factory_has_no_sources(self):
        held = entries("factory.eh3d")
        self.assertEqual([n for n in held if n.startswith(("code/", "cad/", "docs/code/", "origin/"))], [])
        for branch in ("firmware", "assembly", "test", "product"):
            for name, data in files_of(branch).items():
                with self.subTest(file=name):
                    self.assertEqual(held.get(name), data)

    def test_the_return_holds_the_lot_and_nothing_of_the_design(self):
        held = entries("return.eh3d")
        roots = {n.split("/")[0] for n in held if "/" in n}
        self.assertEqual(roots, {"common", "production"})
        project = json.loads(held["project.json"])["id"]
        self.assertEqual(json.loads(held["production/lots/lot-001/lot.json"])["project_id"], project)
        self.assertEqual(json.loads(entries("factory.eh3d")["project.json"])["id"], project)
        for name in ("units.jsonl", "issues.jsonl"):
            data = (EXAMPLE / "factory" / "lots" / "lot-001" / name).read_bytes()
            self.assertEqual(held[f"production/lots/lot-001/{name}"], data)
            self.assertEqual(entries("panel.eh3d")[f"production/lots/lot-001/{name}"], data)


class TheRecords(unittest.TestCase):
    def test_the_images_have_the_size_and_hash_the_record_states(self):
        for target in record("firmware")["targets"]:
            for image in target["images"]:
                data = (EXAMPLE / "firmware" / image["file"]).read_bytes()
                self.assertEqual((image["size"], image["sha256"]), (len(data), hashlib.sha256(data).hexdigest()))

    def test_what_the_units_report_is_in_the_plan_and_the_firmware(self):
        steps = {s["id"] for s in record("test")["steps"]}
        images = {i["sha256"] for t in record("firmware")["targets"] for i in t["images"]}
        lines = (EXAMPLE / "factory" / "lots" / "lot-001" / "units.jsonl").read_text(encoding="utf-8").splitlines()
        for unit in map(json.loads, lines):
            self.assertEqual({s["id"] for s in unit["test"]["steps"]}, steps)
            self.assertTrue({p["sha256"] for p in unit["programmed"]} <= images)

    def test_no_secret_key_is_in_the_example(self):
        for path in EXAMPLE.rglob("*"):
            if not path.is_file():
                continue
            data = path.read_bytes()
            with self.subTest(file=path.name):
                for mark in (b"PRIVATE KEY", b"eh3d-ed25519-secret", b"eh3d-ed25519-locked"):
                    self.assertNotIn(mark, data)
                self.assertNotEqual(path.suffix, ".key")

    def test_the_tutorial_runs_the_steps_of_the_tool(self):
        text = TUTORIAL.read_text(encoding="utf-8")
        for branch in fab.BRANCHES:
            self.assertIn(f"fabrication create panel.eh3d {branch} {branch}", text)
        for word in ("--profile ems", "--profile return", "import-results panel.eh3d return.eh3d", "validate.py"):
            self.assertIn(word, text)


class TheTool(unittest.TestCase):
    """The flow with a stand-in for `eh3d-project`: the order of the steps and what stops it."""

    def fake(self, out: Path, listing: str = "files that leave"):
        calls = []

        def run(*args, expect=0):
            calls.append(args)
            if args[0] == "new":
                return "created panel.eh3d (01900000-0000-7000-8000-000000000000)"
            return listing if args[0] == "export" else ""

        return run, calls

    def test_the_flow_checks_the_return_before_it_imports(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            (out / "factory.eh3d").touch()
            run, _ = self.fake(out)
            with self.assertRaises(fab.Failed):  # a listing that wrote a file
                fab.flow(run, out)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            run, calls = self.fake(out)
            copy = fab.shutil.copyfile
            with mock.patch.object(fab.shutil, "copyfile", lambda a, b: None if Path(a).name == "factory.eh3d" else copy(a, b)):
                pairs = fab.flow(run, out)
            imports = [c for c in calls if c[0] == "import-results"]
            self.assertEqual([("--yes" in c, "--pubkey" in c) for c in imports], [(False, False), (False, True), (True, True)])
            self.assertEqual(len(pairs), 3)
            self.assertNotIn(b"@PROJECT_ID@", (out / "factory_work" / "lots" / "lot-001" / "lot.json").read_bytes())

    def test_a_new_project_without_an_identifier_stops_it(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(fab.Failed):
            fab.flow(lambda *a, **k: "", Path(folder))

    def test_the_runner_demands_the_exit_code(self):
        done = mock.Mock(returncode=3, stdout="listed", stderr="")
        with mock.patch.object(fab.subprocess, "run", return_value=done):
            self.assertEqual(fab.runner(Path("t"), Path("."))("export", expect=3), "listed")
            with self.assertRaises(fab.Failed):
                fab.runner(Path("t"), Path("."))("export")

    def test_the_validator_and_the_publication(self):
        with mock.patch.object(fab.subprocess, "run", return_value=mock.Mock(returncode=2, stdout="EH3D-PKG-015", stderr="")):
            with self.assertRaises(fab.Failed):
                fab.validate(Path("validate.py"), Path("."), [("a.eh3d", "a.pub")])
        with tempfile.TemporaryDirectory() as folder:
            out, example = Path(folder) / "out", Path(folder) / "example"
            out.mkdir()
            example.mkdir()
            for name in fab.PUBLISHED:
                (out / name).write_bytes(b"x")
            (out / "owner.key").write_bytes(b"secret")
            fab.publish(out, example)
            self.assertEqual(sorted(p.name for p in example.iterdir()), sorted(fab.PUBLISHED))

    def test_the_command_line(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(fab.main(["--help"]), 0)
            self.assertEqual(fab.main([]), 1)
            self.assertEqual(fab.main(["--project-tool", "t", "--out", folder]), 1)
            out = str(Path(folder) / "new")
            with mock.patch.object(fab, "flow", return_value=[]), mock.patch.object(fab, "validate"), mock.patch.object(fab, "publish"):
                self.assertEqual(fab.main(["--project-tool", "t", "--out", out, "--validator", "v", "--publish"]), 0)


@unittest.skipUnless(os.environ.get("EH3D_SPEC_DIR"), "EH3D_SPEC_DIR is not set")
class TheValidatorOfTheSpecification(unittest.TestCase):
    def test_it_accepts_the_three_packages_and_their_signatures(self):
        fab.validate(Path(os.environ["EH3D_SPEC_DIR"]) / "tools" / "validate.py", EXAMPLE,
                     [("panel.eh3d", "owner.key.pub"), ("factory.eh3d", "owner.key.pub"), ("return.eh3d", "factory.key.pub")])


@unittest.skipUnless(os.environ.get("EH3D_PROJECT_TOOL"), "EH3D_PROJECT_TOOL is not set")
class TheWholeFlow(unittest.TestCase):
    def test_it_runs_with_the_real_program(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            pairs = fab.flow(fab.runner(Path(os.environ["EH3D_PROJECT_TOOL"]).resolve(), out), out)
            if os.environ.get("EH3D_SPEC_DIR"):
                fab.validate(Path(os.environ["EH3D_SPEC_DIR"]) / "tools" / "validate.py", out, pairs)


if __name__ == "__main__":
    unittest.main()
