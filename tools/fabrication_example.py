#!/usr/bin/env python3
# =============================================================================
# EH3D-DOCS - tools/fabrication_example.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Runs the whole flow of the fabrication tutorial with a real `eh3d-project` on the invented example of
docs/tutorials/fabrication_example, and checks each file with the validator of EH3D-SPEC when it is given.

    python tools/fabrication_example.py --project-tool PATH --out FOLDER [--validator PATH/validate.py] [--publish]

The keys it makes are throw-away keys with no password, written only to the output folder. `--publish` copies the
packages and the public keys (never a secret key) back to the folder of the example. Nothing is built, programmed or sent."""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "docs" / "tutorials" / "fabrication_example"
BRANCHES = ("code", "firmware", "assembly", "test", "product")
PUBLISHED = ("panel.eh3d", "factory.eh3d", "return.eh3d", "owner.key.pub", "factory.key.pub")
PROJECT_ID = re.compile(r"created .*\(([0-9a-f-]{36})\)")


class Failed(Exception):
    pass


def runner(tool: Path, out: Path):
    """A function that runs `eh3d-project` in the output folder and demands the given exit code."""

    def run(*args: str, expect: int = 0) -> str:
        done = subprocess.run([str(tool), *args], cwd=out, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode != expect:
            raise Failed(f"eh3d-project {' '.join(args)} ended with {done.returncode}, not {expect}:\n{done.stdout}{done.stderr}")
        return done.stdout

    return run


def flow(run, out: Path, example: Path = EXAMPLE) -> list[tuple[str, str]]:
    """The steps of the tutorial in its order. Returns the pairs (package, public key) that the validator has to accept."""
    created = run("new", "panel.eh3d", "--name", "Indicator panel")
    found = PROJECT_ID.search(created)
    if not found:
        raise Failed(f"the identifier of the project is not in: {created!r}")
    for branch in BRANCHES:
        run("fabrication", "create", "panel.eh3d", branch, str(example / branch))
    run("fabrication", "validate", "panel.eh3d")
    run("keygen", "owner.key", "--no-password")

    listing = run("export", "panel.eh3d", "factory.eh3d", "--profile", "ems", expect=3)  # shows, writes nothing
    if "src/blink/main.c" in listing or (out / "factory.eh3d").exists():
        raise Failed("the profile ems must not take the sources, and a listing must write nothing")
    run("export", "panel.eh3d", "factory.eh3d", "--profile", "ems", "--key", "owner.key", "--yes")
    run("verify", "factory.eh3d", "--require-project-signature", "--pubkey", "owner.key.pub")

    # the factory: its copy of the package, its lot and its own key
    shutil.copytree(example / "factory", out / "factory_work")
    lot = out / "factory_work" / "lots" / "lot-001" / "lot.json"
    lot.write_bytes(lot.read_bytes().replace(b"@PROJECT_ID@", found.group(1).encode("ascii")))
    shutil.copyfile(out / "factory.eh3d", out / "work.eh3d")
    run("fabrication", "create", "work.eh3d", "production", "factory_work")
    run("keygen", "factory.key", "--no-password")
    run("export", "work.eh3d", "return.eh3d", "--profile", "return", "--key", "factory.key", "--yes")

    # the owner: a return with no key is refused, then listed, then imported
    run("import-results", "panel.eh3d", "return.eh3d", expect=3)
    run("import-results", "panel.eh3d", "return.eh3d", "--pubkey", "factory.key.pub", expect=3)
    run("import-results", "panel.eh3d", "return.eh3d", "--pubkey", "factory.key.pub", "--yes")
    run("sign", "panel.eh3d", "--key", "owner.key", "--project")
    run("verify", "panel.eh3d", "--require-project-signature", "--pubkey", "owner.key.pub")
    return [("panel.eh3d", "owner.key.pub"), ("factory.eh3d", "owner.key.pub"), ("return.eh3d", "factory.key.pub")]


def validate(validator: Path, folder: Path, pairs: list[tuple[str, str]]) -> None:
    for package, key in pairs:
        done = subprocess.run([sys.executable, str(validator), str(folder / package), "--require-project-signature",
                               "--pubkey", str(folder / key)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode != 0:
            raise Failed(f"validate.py refuses {package}:\n{done.stdout}{done.stderr}")


def publish(out: Path, example: Path = EXAMPLE) -> None:
    for name in PUBLISHED:
        shutil.copyfile(out / name, example / name)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-tool", type=Path, required=True, help="the eh3d-project program of EH3D-COMMON")
    parser.add_argument("--out", type=Path, required=True, help="a folder that does not exist yet")
    parser.add_argument("--validator", type=Path, help="tools/validate.py of EH3D-SPEC")
    parser.add_argument("--publish", action="store_true", help="copy the packages and public keys to the example")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return int(stop.code or 0)  # 0 for --help, 2 for wrong use
    try:
        if args.out.exists():
            raise Failed(f"{args.out} exists already")
        args.out.mkdir(parents=True)
        out = args.out.resolve()
        pairs = flow(runner(args.project_tool.resolve(), out), out)
        if args.validator:
            validate(args.validator.resolve(), out, pairs)
        if args.publish:
            publish(out)
    except (Failed, OSError) as error:
        print(f"FABRICATION_EXAMPLE=FAIL {error}")
        return 1
    print(f"FABRICATION_EXAMPLE=PASS validator={'yes' if args.validator else 'not run'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
