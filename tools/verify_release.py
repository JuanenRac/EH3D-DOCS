#!/usr/bin/env python3
# =============================================================================
# EH3D-DOCS - tools/verify_release.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Checks the packages of a release against their sum and their signature (docs/RELEASE_KEY.md).

    python tools/verify_release.py --dir DOWNLOADS --signers allowed_signers      # every package in a folder
    python tools/verify_release.py --repo EH3D-AUTOLEVEL --signers allowed_signers  # download the newest release of one repository and check it
    python tools/verify_release.py --all --signers allowed_signers                # the same for the programs that publish binaries
    python tools/verify_release.py --all --dist .. --signers allowed_signers      # without GitHub: the newest release of every repository in the folder of releases

Every file of the folder has to be vouched for, and each one that nothing vouches for is named and fails. A `.sha256` next to a file must match it and a `.sig` must be a
good signature of the namespace `eh3d-release` made by a signer of the file given with --signers; a file with a `.sha256` and no `.sig` is a failure (nothing signed it),
except an `.apk`. A file with neither has to be named by the signed record with its sum. SHA256SUMS must agree with the files that are here, and a folder inside the folder
is a failure. A file that the record names and is not there is a warning with --dir and a failure with --repo and --all.

The record of a release, `eh3d-release.json` (repository, version, and the name, architecture, size and SHA-256 of every file), is signed the same way. It is demanded for
every version later than the last one of the repository published without it (`LAST_WITHOUT_RECORD`; a repository that is not listed never published without one) and by
any release that publishes the record or its signature. When it is there it must be signed, and every file must be listed in it with its sum, of its repository and
version. An earlier release that publishes neither is judged by the `.sig` of each package, as before. An `.apk` has no `.sig` of its own: the record is what signs it.

The version is checked too: with --repo and --all the files and the record must be of the tag of the release; with --version (any mode) they must be of that version.
The repository and the version of a file are read from its name. Exit code: 0 when every package is good, 1 when any is not, 2 for a wrong use.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

NAMESPACE = "eh3d-release"
OWNER = "JuanenRac"
RECORD = "eh3d-release.json"
SUMS = "SHA256SUMS"
SIDECARS = (".sha256", ".sig")
APK_REPO = "EH3D-ANDROID-CONTROL"
# the last version of each repository that was published without a record; every later one has it
LAST_WITHOUT_RECORD = {
    "EH3D-ANDROID-CONTROL": "0.1.7",
    "EH3D-AUTOLEVEL": "0.1.2",
    "EH3D-BUNGARD-GUI": "0.3.0",
    "EH3D-CAM-DEBUGGER": "0.0.8",
    "EH3D-DRILLPRO": "0.2.2",
    "EH3D-GERBERVIEWER": "0.1.0",
    "EH3D-ISOCAM": "0.1.7",
    "EH3D-NODE-BUNGARD": "0.0.8",
    "EH3D-NODE-BUNGARD-AUX": "0.1.1",
    "EH3D-NODE-BUNGARD-HMI": "0.1.2",
    "EH3D-NODE-HMI-GUI": "0.1.2",
    "EH3D-PHOENIX-3DP": "0.0.8",
    "EH3D-PHOENIX-CAD": "0.1.4",
    "EH3D-PHOENIX-CNC": "0.2.3",
    "EH3D-PHOENIX-LASER": "0.1.6",
    "EH3D-PHOENIX-PCB": "0.1.6",
    "EH3D-PHOENIX-PNP": "0.1.4",
    "EH3D-ROUTEPRO": "0.1.9",
    "EH3D-SERVER": "0.2.5",
    "EH3D-STENCILCAM": "0.1.3",
    "EH3D-STUDIO": "0.2.0",
    "EH3D-SUITE-LAUNCHER": "0.0.7",
    "EH3D-TOOL-MANAGER": "0.1.2",
    "EH3D-VISION-STUDIO": "0.1.4",
}
# the programs of the suite whose releases carry binaries (the repositories with a release-binaries.yml)
DESKTOP_TOOLS = (
    "EH3D-AUTOLEVEL",
    "EH3D-BUNGARD-GUI",
    "EH3D-CAM-DEBUGGER",
    "EH3D-DRILLPRO",
    "EH3D-GERBERVIEWER",
    "EH3D-ISOCAM",
    "EH3D-PHOENIX-3DP",
    "EH3D-PHOENIX-CAD",
    "EH3D-PHOENIX-CNC",
    "EH3D-PHOENIX-LASER",
    "EH3D-PHOENIX-PCB",
    "EH3D-PHOENIX-PNP",
    "EH3D-ROUTEPRO",
    "EH3D-SERVER",
    "EH3D-STENCILCAM",
    "EH3D-SUITE-LAUNCHER",
    "EH3D-TOOL-MANAGER",
    "EH3D-VISION-STUDIO",
)


def sum_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def expected_sum(sha_file: Path) -> str:
    """The hash that a `.sha256` file holds (the first word of its first line)."""
    words = sha_file.read_text(encoding="utf-8", errors="replace").split()
    return words[0].lower() if words else ""


def verify_signature(package: Path, signature: Path, signers: Path) -> bool:
    # given through a pipe: the ssh-keygen of Windows reads a redirected file many times more slowly, and a large package ran out of time
    done = subprocess.run(
        ["ssh-keygen", "-Y", "verify", "-f", str(signers), "-I", NAMESPACE, "-n", NAMESPACE, "-s", str(signature)],
        input=package.read_bytes(), capture_output=True, timeout=300,
    )
    return done.returncode == 0 and b"Good" in done.stdout


def release_of(name: str) -> tuple[str | None, str | None]:
    """The repository and the version a file of a release is named for (`eh3d-server-0.2.6-linux-x86_64.tar.gz`: EH3D-SERVER, 0.2.6); None for what the name does not say."""
    if name.startswith(APK_REPO) and name.endswith(".apk"):
        return APK_REPO, None
    found = re.match(r"(?P<program>[A-Za-z0-9-]+?)-(?P<version>\d+(?:\.\d+){2,3})(?=[-.])", name)
    if not found:
        return None, None
    program = found.group("program").lower().removeprefix("eh3d-")
    return "EH3D-" + program.upper(), found.group("version")


def numbers(version: str) -> tuple[int, ...]:
    parts = [int(part) for part in version.split(".")]
    return tuple(parts + [0] * (4 - len(parts)))


def needs_record(repo: str, version: str) -> bool:
    """Whether that version of that repository was published with a record: every one later than the last published without."""
    floor = LAST_WITHOUT_RECORD.get(repo)
    if floor is None or not re.fullmatch(r"\d+(\.\d+){0,3}", version):
        return True
    return numbers(version) > numbers(floor)


def read_record(folder: Path, signers: Path) -> tuple[dict | None, list[str]]:
    """The record in a folder, once its signature and its form are good: (record, []). (None, []) when the folder has neither the record nor its signature."""
    record, signature = folder / RECORD, folder / (RECORD + ".sig")
    if not record.is_file() and not signature.is_file():
        return None, []
    if not record.is_file():
        return None, [f"{RECORD}.sig is here and {RECORD} is not"]
    if not signature.is_file():
        return None, [f"{RECORD}: no .sig next to it (nobody signed it)"]
    if not verify_signature(record, signature, signers):
        return None, [f"{RECORD}: the signature is not a good one of the release key"]
    try:
        document = json.loads(record.read_text(encoding="utf-8"))
        if (document["format"], document["format_version"]) != ("eh3d-release", 1):
            raise ValueError
        files = {entry["name"]: (entry["sha256"], entry["arch"]) for entry in document["files"]}
        if len(files) != len(document["files"]) or not all(isinstance(document[key], str) for key in ("repository", "version")):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        return None, [f"{RECORD} is not a record of a release"]
    return {"repository": document["repository"], "version": document["version"], "files": files}, []


def sum_list_problems(folder: Path) -> list[str]:
    """What is wrong with SHA256SUMS against the files that are here (a name that is not here is not judged: the record says what is missing)."""
    listed = folder / SUMS
    if not listed.is_file():
        return []
    problems = []
    for line in listed.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        found = re.fullmatch(r"([0-9a-fA-F]{64}) [ *](.+)", line.rstrip())
        if not found:
            problems.append(f"{SUMS}: a line is not `sum  name`")
            continue
        path = folder / found.group(2)
        if Path(found.group(2)).name == found.group(2) and path.is_file() and sum_of(path) != found.group(1).lower():
            problems.append(f"{SUMS}: the sum of {path.name} does not match")
    return problems


def files_to_check(folder: Path, signers: Path) -> tuple[list[Path], list[str]]:
    """Every file of a folder that has to be vouched for, and a problem for each entry that nothing can check.

    A `.sha256` or a `.sig` is checked together with the file it is next to. The record, its signature, SHA256SUMS and the file of signers are judged apart."""
    entries = sorted(folder.iterdir())
    names = {entry.name for entry in entries if entry.is_file()}
    apart = {RECORD, RECORD + ".sig", SUMS}
    main_names = {name for name in names if not name.endswith(SIDECARS)}
    files, problems = [], []
    for entry in entries:
        name = entry.name
        if entry.is_dir():
            problems.append(f"{name}: a folder, nothing in it is checked")
        elif name in apart or (signers.is_file() and entry.samefile(signers)):
            continue
        elif not name.endswith(SIDECARS):
            files.append(entry)
        elif name.rsplit(".", 1)[0] not in main_names | apart:
            problems.append(f"{name}: the file it belongs to is not here, so nothing checks it")
    return files, problems


def verify_folder(folder: Path, signers: Path, repo: str | None = None, version: str | None = None, absent: list[str] | None = None) -> list[str]:
    """The problems of the files in a folder (empty: every one is good). Without a package at all it is a problem too. `repo` and `version` are what the release
    is expected to be, when that is known. A file that the record names and is not here is a problem, unless a list `absent` is given to receive it instead."""
    files, problems = files_to_check(folder, signers)
    if not files:
        return problems + [f"{folder.name}: no package in it"]
    record, found = read_record(folder, signers)
    problems.extend(found)
    if record is not None:
        if repo and record["repository"] != f"{OWNER}/{repo}":
            problems.append(f"{RECORD} is the record of {record['repository']}, not of {OWNER}/{repo}")
        if version and record["version"] != version:
            problems.append(f"{RECORD} is the record of the version {record['version']}, not of {version}")
        here = {path.name for path in files}
        gone = [f"{name}: {RECORD} names it and it is not here" for name in sorted(record["files"]) if name not in here]
        (problems if absent is None else absent).extend(gone)
    problems.extend(sum_list_problems(folder))
    for package in files:
        sha_file, signature = package.with_name(package.name + ".sha256"), package.with_name(package.name + ".sig")
        if sha_file.is_file() and sum_of(package) != expected_sum(sha_file):
            problems.append(f"{package.name}: the sum does not match its .sha256")
            continue
        if signature.is_file():
            if not verify_signature(package, signature, signers):
                problems.append(f"{package.name}: the signature is not a good one of the release key")
                continue
        elif sha_file.is_file():
            if not (package.suffix == ".apk" and record is not None):
                problems.append(f"{package.name}: no .sig next to it (nobody signed it)")
                continue
        elif record is None:
            problems.append(f"{package.name}: nothing to check it with (no .sig, no .sha256 and no good {RECORD})")
            continue
        problems.extend(check_release(package, record, repo, version))
    return problems


def check_release(package: Path, record: dict | None, repo: str | None, version: str | None) -> list[str]:
    """The problems of what release a signed package is: its repository, its version and, when the release has one, its entry in the record."""
    name = package.name
    named_repo, named_version = release_of(name)
    if record is not None:
        repo = repo or record["repository"].removeprefix(f"{OWNER}/")
        version = version or record["version"]
    # an extra file of a release carries a word after the program (`eh3d-phoenix-pcb-kit-...`): it is taken when the signed record names it
    extra = record is not None and name in record["files"] and bool(repo) and bool(named_repo) and named_repo.startswith(f"{repo}-")
    if repo and named_repo and named_repo != repo and not extra:
        return [f"{name}: it is named for {named_repo}, not for {repo}"]
    if version and named_version and named_version != version:
        return [f"{name}: it is named for the version {named_version}, not for {version}"]
    if record is not None:
        if name not in record["files"]:
            return [f"{name}: {RECORD} does not name it"]
        if record["files"][name][0] != sum_of(package):
            return [f"{name}: it is not the file that {RECORD} names"]
        return []
    repo, version = repo or named_repo, version or named_version
    if repo is None or version is None:
        return [f"{name}: which release it is cannot be told from its name, and there is no {RECORD}"]
    if needs_record(repo, version):
        return [f"{name}: {repo} {version} is published with {RECORD}, and it is not here (download it and its .sig too)"]
    return []


def download_latest(repo: str, target: Path) -> str:
    """Downloads the newest release of a repository and gives its version (the tag without the v)."""
    slug = f"{OWNER}/{repo}"
    tag = subprocess.run(["gh", "release", "view", "--repo", slug, "--json", "tagName", "--jq", ".tagName"], check=True, capture_output=True, text=True, timeout=60).stdout.strip()
    subprocess.run(["gh", "release", "download", tag, "--repo", slug, "--dir", str(target), "--clobber"], check=True, timeout=600)
    return tag.removeprefix("v")


def local_release(root: Path, repo: str) -> tuple[str, Path] | None:
    """The newest release of a repository in a folder of releases (`<root>/<repo>/dist/release-X.Y.Z`, or `<root>/<repo>/release-X.Y.Z` on a share): (version, folder)."""
    found: dict[tuple[int, ...], tuple[str, Path]] = {}
    for base in (root / repo / "dist", root / repo):
        if not base.is_dir():
            continue
        for child in base.iterdir():
            match = re.fullmatch(r"release-(\d+(?:\.\d+){2,3})", child.name)
            if match and child.is_dir():
                found.setdefault(numbers(match.group(1)), (match.group(1), child))
    return found[max(found)] if found else None


def local_repositories(root: Path) -> list[str]:
    """The repositories of the suite that have a release in the folder of releases."""
    return sorted(child.name for child in root.iterdir() if child.is_dir() and child.name.startswith("EH3D-") and local_release(root, child.name))


class UsageParser(argparse.ArgumentParser):
    """An argument parser that ends a wrong use with exit code 2, as docs/CONVENTIONS.md says for the command-line tools of the suite."""

    def error(self, message: str):
        self.exit(2, f"{self.prog}: error: {message}\n")


def main(argv: list[str] | None = None) -> int:
    parser = UsageParser(description="Check the sum and the signature of the packages of a release")
    parser.add_argument("--signers", required=True, help="the allowed_signers file of docs/RELEASE_KEY.md")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dir", help="a folder with the downloaded packages")
    group.add_argument("--repo", help="download the newest release of this repository and check it")
    group.add_argument("--all", action="store_true", help="the programs of the suite that publish binaries, one after the other")
    parser.add_argument("--version", help="the version the packages have to be (with --repo the release must also be tagged with it); not with --all")
    parser.add_argument("--dist", metavar="FOLDER", help="with --repo or --all: check the newest release in this folder of releases (the repositories with their dist folder, or a copy on a share) instead of asking GitHub; --all is then every repository that has a release there")
    args = parser.parse_args(argv)
    if args.version and args.all:
        parser.error("--version is not used with --all")
    if args.dist and args.dir:
        parser.error("--dist is used with --repo or --all, not with --dir")
    signers = Path(args.signers)
    if not signers.is_file():
        print(f"VERIFY_RELEASE=FAIL no signers file {signers}", file=sys.stderr)
        return 2
    problems: list[str] = []
    if args.dir and not Path(args.dir).is_dir():
        print(f"VERIFY_RELEASE=FAIL no folder {args.dir}", file=sys.stderr)
        return 2
    if args.dir:
        absent: list[str] = []
        problems = verify_folder(Path(args.dir), signers, version=args.version, absent=absent)
        for line in absent:
            print("WARNING " + line)
    elif args.dist:
        root = Path(args.dist)
        if not root.is_dir():
            print(f"VERIFY_RELEASE=FAIL no folder of releases {root}", file=sys.stderr)
            return 2
        repos = local_repositories(root) if args.all else [args.repo]
        if not repos:
            problems.append(f"{root}: no repository with a release in it")
        for repo in repos:
            found = local_release(root, repo)
            if found is None:
                problems.append(f"{repo}: no release folder in {root}")
                continue
            version, folder = found
            if args.version and args.version != version:
                problems.append(f"{repo}: the newest release is {version}, not {args.version}")
            of_this = [f"{repo} {version}: {line}" for line in verify_folder(folder, signers, repo=repo, version=version)]
            print(f"{repo} {version}: {'FAIL' if of_this else 'ok'}")
            problems.extend(of_this)
    else:
        if args.all:
            print("checking: " + ", ".join(DESKTOP_TOOLS))
        for repo in (DESKTOP_TOOLS if args.all else (args.repo,)):
            with tempfile.TemporaryDirectory() as tmp:
                try:
                    version = download_latest(repo, Path(tmp))
                except (OSError, subprocess.SubprocessError) as error:
                    problems.append(f"{repo}: the release could not be downloaded ({error})")
                    continue
                if args.version and args.version != version:
                    problems.append(f"{repo}: the newest release is {version}, not {args.version}")
                problems.extend(f"{repo}: {line}" for line in verify_folder(Path(tmp), signers, repo=repo, version=version))
    for line in problems:
        print(line)
    print("VERIFY_RELEASE=" + ("FAIL" if problems else "PASS"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
