#!/usr/bin/env python3
# =============================================================================
# EH3D-DOCS - tools/suite_contract.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Checks that the repositories of the suite fit each other: the relations that no repository can check by itself.

    python -I tools/suite_contract.py --workspace ..            every check on the repositories next to this one
    python -I tools/suite_contract.py --workspace .. --only paths   a single check
    python -I tools/suite_contract.py --workspace .. --strict      a finding that is only a warning also fails

The checks:

    manifests   every eh3d.project.json is JSON with a name that is the folder and a version of dotted numbers, and the parser of EH3D-UPDATER (when it is there) accepts it
    tools       every repository holds the shared ci_validate.py of this one (same tools version in the header, same code)
    paths       a dependency of a Cargo.toml on a sibling by path says which version of it the program needs (`version = ">=0.0.1", path = "../EH3D-X"`)
    versions    the version that SUITE_MAP.md gives for a repository is its newest release (its manifest, with no release tag); behind a release tag it is an ERROR
    ports       the screens and the server agree on the port of the server
    templates   every repository has the issue forms and the pull-request template that docs/suite.json lists (github_templates); only warnings
    translations a section of a translated README that is older than the same section of the English one (from the history of git; only warnings)
    routes      every route of the server that a client writes in its sources is in docs/openapi.json of EH3D-SERVER, with its method when the call names it
    settings    the copies of the settings contract that Studio, the phone apps and the screens carry are the one of EH3D-SERVER
    nodes       the routes, query words and fields of the node of the drill head (EH3D-NODE-BUNGARD-AUX) that EH3D-SERVER asks for are in the firmware
    constants   the values that docs/suite.json holds (port of the server in every place that repeats it, the manifest name and schema, the README languages, the rpm field of the panel,
                the shape of a version) are the ones the repositories use; only warnings

A finding is an ERROR (the relation is broken) or a WARNING (it is drifting). The last line is SUITE_CONTRACT=PASS or SUITE_CONTRACT=FAIL; a repository that is not
next to this one is skipped, so the check runs on whatever is there. The known exceptions are in docs/suite_contract_allow.txt, one `check repository` per line.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = re.compile(r"^\d+(\.\d+){2,3}$")


class Finding:
    def __init__(self, check: str, repo: str, level: str, text: str) -> None:
        self.check, self.repo, self.level, self.text = check, repo, level, text

    def __str__(self) -> str:
        return f"{self.level} [{self.check}] {self.repo}: {self.text}"


def repos(workspace: Path) -> list[Path]:
    return sorted(p for p in workspace.glob("EH3D-*") if p.is_dir() and (p / "eh3d.project.json").is_file())


def manifest_of(repo: Path) -> dict | None:
    try:
        data = json.loads((repo / "eh3d.project.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def real_parser(workspace: Path):
    """The parse_manifest function of the updater (the one that reads the manifests in the field), or None when EH3D-UPDATER is not next to this repository."""
    path = workspace / "EH3D-UPDATER" / "src" / "eh3d_updater" / "project_manifest.py"
    if not path.is_file():
        return None
    import importlib.util
    import types

    # The module is loaded as a part of a package of its own, because it imports its neighbours with a relative import when it checks a pattern.
    # The entries stay in sys.modules: the parser imports its neighbours when it is called, after this function has returned.
    prefix = "eh3d_contract_project_manifest_pkg"
    for name in [n for n in sys.modules if n == prefix or n.startswith(prefix + ".")]:
        sys.modules.pop(name, None)
    package = types.ModuleType(prefix)
    package.__path__ = [str(path.parent)]
    sys.modules[prefix] = package
    spec = importlib.util.spec_from_file_location(prefix + ".project_manifest", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # the dataclasses of the module look themselves up here
    try:
        spec.loader.exec_module(module)
    except Exception:  # noqa: BLE001 - a parser that does not load is not a finding about a manifest
        sys.modules.pop(spec.name, None)
        return None
    return getattr(module, "parse_manifest", None)


def check_manifests(workspace: Path) -> list[Finding]:
    out: list[Finding] = []
    parse = real_parser(workspace)
    for repo in repos(workspace):
        m = manifest_of(repo)
        if m is None:
            out.append(Finding("manifests", repo.name, "ERROR", "eh3d.project.json is not a JSON object"))
            continue
        if parse is not None:
            try:
                parse((repo / "eh3d.project.json").read_text(encoding="utf-8"), expected_name=repo.name)
            except ValueError as error:
                out.append(Finding("manifests", repo.name, "ERROR", f"the parser of EH3D-UPDATER rejects the manifest: {error}"))
        name, version = m.get("name"), m.get("version")
        if name != repo.name:
            out.append(Finding("manifests", repo.name, "ERROR", f"the name in the manifest is {name!r}"))
        if not isinstance(version, str) or not VERSION.match(version):
            out.append(Finding("manifests", repo.name, "ERROR", f"the version {version!r} is not dotted numbers"))
    return out


PATH_DEP = re.compile(r"^\s*([A-Za-z0-9_-]+)\s*=\s*\{([^}]*)\}", re.M)


def check_paths(workspace: Path) -> list[Finding]:
    out: list[Finding] = []
    for repo in repos(workspace):
        cargo = repo / "Cargo.toml"
        if not cargo.is_file():
            continue
        for m in PATH_DEP.finditer(cargo.read_text(encoding="utf-8", errors="replace")):
            body = m.group(2)
            path = re.search(r'path\s*=\s*"(\.\./[^"]+)"', body)
            if path and "version" not in body:
                out.append(Finding("paths", repo.name, "WARNING", f"{m.group(1)} reaches {path.group(1)} with no version"))
    return out


ROW = re.compile(r"^\|\s*\[(EH3D-[A-Z0-9-]+)\]\([^)]*\)\s*\|[^|]*\|[^|]*\|\s*([^|]*?)\s*\|")


def released_version(repo: Path) -> str | None:
    """The newest release a repository has published (its newest `v<version>` tag), or None when it has no tag."""
    import subprocess

    try:
        done = subprocess.run(["git", "-C", str(repo), "tag", "--list", "v*"], capture_output=True, text=True, timeout=20)
        tags = [x[1:] for x in done.stdout.split() if VERSION.match(x[1:])]
    except (OSError, subprocess.SubprocessError):
        return None
    if not tags:
        return None
    return max(tags, key=lambda v: tuple(int(n) for n in v.split(".")) + (0,) * (4 - v.count(".") - 1))


def shown_version(repo: Path) -> str | None:
    """The version the map shows for a repository: the newest release it has published (its newest `v<version>` tag), and the version of its manifest when it has no tag, because a manifest that is ahead of the releases is work not published yet."""
    manifest = manifest_of(repo) if repo.is_dir() else None
    fallback = manifest.get("version") if manifest else None
    released = released_version(repo)
    if released is not None:
        return released
    return fallback if isinstance(fallback, str) else None


def check_versions(workspace: Path) -> list[Finding]:
    out: list[Finding] = []
    here = workspace / "EH3D-DOCS" / "docs" / "SUITE_MAP.md"
    if not here.is_file():
        return out
    for line in here.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if not m:
            continue
        name, shown = m.group(1), m.group(2)
        repo = workspace / name
        version = shown_version(repo) if repo.is_dir() else None
        if version is None or not VERSION.match(shown):
            continue
        if version != shown:
            # a map that is behind a release that exists is an error (it is written with --write-map); behind a manifest that has no release yet it is only drifting
            level = "ERROR" if released_version(repo) is not None else "WARNING"
            out.append(Finding("versions", name, level, f"SUITE_MAP says {shown} and the newest release (or the manifest, with no release) says {version}"))
    return out


# the cells of a row of the map: the repository (with its link), the kind, the state, the release and what it is for
CELLS = re.compile(r"^(\|\s*\[(EH3D-[A-Z0-9-]+)\]\([^)]*\)\s*\|[^|]*\|[^|]*\|)(\s*)([^|]*?)(\s*)(\|.*)$")


def write_map(workspace: Path, write: bool = True) -> list[str]:
    """Puts in the Release column of SUITE_MAP.md the newest published release of each repository (its manifest version when it has no release tag) that is in the workspace, and nothing else: the words of the map are a person's.
    Returns what changed, as `<repository>: <old> -> <new>`; with `write` false it changes nothing."""
    here = workspace / "EH3D-DOCS" / "docs" / "SUITE_MAP.md"
    if not here.is_file():
        return []
    raw = here.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    lines = raw.replace("\r\n", "\n").split("\n")
    changed: list[str] = []
    for i, line in enumerate(lines):
        m = CELLS.match(line)
        if not m:
            continue
        name, shown = m.group(2), m.group(4)
        repo = workspace / name
        version = shown_version(repo) if repo.is_dir() else None
        if not isinstance(version, str) or not VERSION.match(version) or version == shown:
            continue
        lines[i] = f"{m.group(1)}{m.group(3)}{version}{m.group(5)}{m.group(6)}"
        changed.append(f"{name}: {shown} -> {version}")
    if changed and write:
        text = "\n".join(lines)
        here.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    return changed


def check_ports(workspace: Path) -> list[Finding]:
    out: list[Finding] = []
    server = workspace / "EH3D-SERVER" / "src" / "config.rs"
    if not server.is_file():
        return out
    match = re.search(r"\b(\d{4,5})\b", "\n".join(l for l in server.read_text(encoding="utf-8", errors="replace").splitlines() if "port" in l.lower()))
    port = match.group(1) if match else None
    if port is None:
        return out
    for screen in ("EH3D-NODE-BUNGARD-HMI", "EH3D-NODE-HMI-GUI"):
        cfg = workspace / screen / "core" / "hmi_config.hpp"
        if cfg.is_file():
            text = cfg.read_text(encoding="utf-8", errors="replace")
            found = re.search(r"server_port\s*=\s*(\d+)", text)
            if found and found.group(1) != port:
                out.append(Finding("ports", screen, "ERROR", f"the screen looks for the server on port {found.group(1)} and the server listens on {port}"))
    return out


def check_tools(workspace: Path) -> list[Finding]:
    """Every repository holds the shared validator of EH3D-DOCS: the same tools version in its header and the same code. A warning, because a repository that is busy is synchronised later."""
    sync_path = HERE / "sync_shared_tools.py"
    if not (workspace / "EH3D-DOCS" / "tools" / "ci_validate.py").is_file() or not sync_path.is_file():
        return []
    import importlib.util

    spec = importlib.util.spec_from_file_location("eh3d_contract_sync", sync_path)
    sync = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sync)
    out: list[Finding] = []
    for text in sync.canonical_problems(workspace):
        repo, _, message = text.partition(": ")
        out.append(Finding("tools", repo, "WARNING", message))
    for repo in sync.differing(workspace, "ci_validate.py").get("ci_validate.py", []):
        out.append(Finding("tools", repo, "WARNING", "ci_validate.py is not the copy of EH3D-DOCS"))
    return out


def load_suite(workspace: Path) -> dict | None:
    """docs/suite.json of the EH3D-DOCS that is in the workspace; None when there is none or it is damaged."""
    path = workspace / "EH3D-DOCS" / "docs" / "suite.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


#: Places that repeat the port of the server: (repository, file, regular expression with the port as its first group). A file that is not there is skipped.
PORT_SITES = (
    ("EH3D-SERVER", "eh3d.project.json", r'"port"\s*:\s*(\d+)'),
    ("EH3D-SERVER", "server.cfg.example", r"^listen\s*=\s*[\d.]+:(\d+)"),
    ("EH3D-SERVER", "src/config.rs", r'listen:\s*"[\d.]+:(\d+)"'),
    ("EH3D-STUDIO", "run.sh", r"127\.0\.0\.1:(\d+)"),
    ("EH3D-STUDIO", "run.bat", r"127\.0\.0\.1:(\d+)"),
    ("EH3D-STUDIO", "src/pages/Configure.tsx", r'key:\s*"listen",\s*value:\s*"[\d.]+:(\d+)"'),
    ("EH3D-DRILLPRO", "config/machine.cfg.example", r"^server_address\s*=\s*[\w.-]+:(\d+)"),
    ("EH3D-ROUTEPRO", "config/machine.cfg.example", r"^server_address\s*=\s*[\w.-]+:(\d+)"),
    ("EH3D-BUNGARD-GUI", "src/gui/head.rs", r"Some\(\(h, _\)\) => \(h, (\d+)\)"),
)
RPM_FIELD = ("EH3D-COMMON", "firmware_base/core/keyboard.hpp", r'\{"spindle_max_rpm",\s*FieldKind::Number,\s*(\d+),\s*(\d+)')


def check_constants(workspace: Path) -> list[Finding]:
    """The values of docs/suite.json against the repositories that repeat them. Warnings only: a repository that is behind is carried later."""
    suite = load_suite(workspace)
    out: list[Finding] = []
    if suite is None:
        return out
    port = str((suite.get("server") or {}).get("port", ""))
    for repo_name, rel, pattern in PORT_SITES:
        path = workspace / repo_name / rel
        if not port or not path.is_file():
            continue
        for found in re.finditer(pattern, path.read_text(encoding="utf-8", errors="replace"), re.M):
            if found.group(1) != port:
                out.append(Finding("constants", repo_name, "WARNING", f"{rel} uses the server port {found.group(1)} and docs/suite.json says {port}"))
    rpm = suite.get("spindle_rpm") or {}
    path = workspace / RPM_FIELD[0] / RPM_FIELD[1]
    if path.is_file() and "field_min" in rpm and "field_max" in rpm:
        found = re.search(RPM_FIELD[2], path.read_text(encoding="utf-8", errors="replace"))
        if found and (found.group(1), found.group(2)) != (str(rpm["field_min"]), str(rpm["field_max"])):
            out.append(Finding("constants", RPM_FIELD[0], "WARNING", f"{RPM_FIELD[1]} bounds the rpm field to {found.group(1)}..{found.group(2)} and docs/suite.json says {rpm['field_min']}..{rpm['field_max']}"))
    manifest_rules = suite.get("manifest") or {}
    version_rule = re.compile((suite.get("version") or {}).get("pattern") or VERSION.pattern)
    languages = suite.get("languages") or []
    for repo in repos(workspace):
        m = manifest_of(repo) or {}
        if manifest_rules.get("ecosystem") and m.get("ecosystem") not in (None, manifest_rules["ecosystem"]):
            out.append(Finding("constants", repo.name, "WARNING", f"the manifest says ecosystem {m.get('ecosystem')!r} and docs/suite.json says {manifest_rules['ecosystem']!r}"))
        if manifest_rules.get("schema_versions") and m.get("schema_version") not in (None, *manifest_rules["schema_versions"]):
            out.append(Finding("constants", repo.name, "WARNING", f"the manifest has schema_version {m.get('schema_version')!r}, not one of {manifest_rules['schema_versions']}"))
        if isinstance(m.get("version"), str) and not version_rule.match(m["version"]):
            out.append(Finding("constants", repo.name, "WARNING", f"the version {m['version']!r} does not have the shape docs/suite.json gives"))
        if not languages:
            continue
        files = [lang.get("readme") for lang in languages if lang.get("readme")]
        for name in files:
            if not (repo / name).is_file():
                out.append(Finding("constants", repo.name, "WARNING", f"{name} is missing (docs/suite.json lists {len(files)} README languages)"))
        main = repo / files[0] if files else None
        if main is not None and main.is_file():
            text = main.read_text(encoding="utf-8", errors="replace")
            for name in files[1:]:
                if (repo / name).is_file() and f"({name})" not in text and f'"{name}"' not in text:
                    out.append(Finding("constants", repo.name, "WARNING", f"{files[0]} has no link to {name} in its language line"))
    return out


def check_templates(workspace: Path) -> list[Finding]:
    """Each repository (and the Updater of the whole family) has the issue forms and the pull-request template listed in docs/suite.json. A warning: it is a courtesy to the people who report."""
    suite = load_suite(workspace)
    wanted = (suite or {}).get("github_templates") or []
    out: list[Finding] = []
    folders = list(repos(workspace))
    family = workspace / "ELECTRO-HOBBY-3D-UPDATER"
    if family.is_dir():
        folders.append(family)
    for repo in folders:
        missing = [rel for rel in wanted if not (repo / rel).is_file() or not (repo / rel).read_text(encoding="utf-8", errors="replace").strip()]
        if missing:
            out.append(Finding("templates", repo.name, "WARNING", "missing or empty: " + ", ".join(missing)))
    return out


def check_translations(workspace: Path) -> list[Finding]:
    """A section of README_xx.md that is older than the English one is a warning: the translation has not followed the text. A repository without a git history is not compared."""
    spec = importlib.util.spec_from_file_location("eh3d_contract_readme_staleness", HERE / "readme_staleness.py")
    if spec is None or spec.loader is None:
        return []
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:  # noqa: BLE001 - a tool that does not load is not a finding about a README
        return []
    finally:
        sys.modules.pop(spec.name, None)
    out: list[Finding] = []
    for repo in repos(workspace):
        findings, _notes = module.staleness(repo)
        out += [Finding("translations", repo.name, "WARNING", text) for text in findings]
    return out


# ---- what the clients ask the server for, and what the server asks a node for ------------------------------------------------------

#: The programs that talk to EH3D-SERVER: repository -> (the folders of its sources, whether it also writes routes without the `/api/v1` of the start, after a base of its own).
#: The nodes are not clients, and the folder of EH3D-PHOENIX-3DP that talks to printers of other makers is left out below (their routes look like ours).
CLIENTS = {
    "EH3D-STUDIO": (("src",), True),
    "EH3D-ANDROID-CONTROL": (("app/src/main/java",), True),
    "EH3D-IOS-CONTROL": (("Sources",), True),
    "EH3D-NODE-HMI-GUI": (("core", "main"), False),
    "EH3D-NODE-BUNGARD-HMI": (("core", "main"), False),
    **{name: (("src", "crates"), False) for name in (
        "EH3D-COMMON", "EH3D-WATCH", "EH3D-BUNGARD-GUI", "EH3D-DRILLPRO", "EH3D-ROUTEPRO", "EH3D-TOOL-MANAGER", "EH3D-VISION-STUDIO", "EH3D-AUTOLEVEL", "EH3D-ISOCAM",
        "EH3D-STENCILCAM", "EH3D-CAM-DEBUGGER", "EH3D-PHOENIX-CAD", "EH3D-PHOENIX-CNC", "EH3D-PHOENIX-LASER", "EH3D-PHOENIX-PCB", "EH3D-PHOENIX-PNP", "EH3D-PHOENIX-3DP")},
}
CODE_FILES = (".ts", ".tsx", ".kt", ".swift", ".rs", ".cpp", ".hpp")
NOT_SOURCES = re.compile(r"(^|/)(tests?|testdata|target|build|node_modules|p3dp-link)(/|$)|\.test\.|(^|/)test_|_test\.|simserver|(^|/)sim\.rs$")
METHODS = "GET|POST|PUT|DELETE|PATCH"
STRING = r"""(?:"((?:[^"\\\n]|\\.)*)"|`([^`\n]*)`)"""
INTERPOLATION = re.compile(r"\$\{(?:[^{}]|\{[^{}]*\})*\}|\\\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|\$[A-Za-z_]\w*|\{[^{}\s\"]*\}|%[sdu]")


def code_of(path: Path) -> str:
    """The text of a source file with no whole-line comments and, for Rust, with no test module at its end."""
    text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    if path.suffix == ".rs":
        text = re.split(r"^#\[cfg\(test\)\]\s*\n(?:pub(?:\(crate\))? )?mod ", text, maxsplit=1, flags=re.M)[0]
    return "\n".join("" if line.lstrip().startswith(("//", "*", "/*", "#!")) else line for line in text.split("\n"))


def openapi_routes(workspace: Path) -> dict[tuple[str, ...], set[str]] | None:
    """The routes of the server's docs/openapi.json as segments (a parameter is `{}`) with their methods; None when the server is not here."""
    path = workspace / "EH3D-SERVER" / "docs" / "openapi.json"
    if not path.is_file():
        return None
    out: dict[tuple[str, ...], set[str]] = {}
    for route, item in json.loads(path.read_text(encoding="utf-8")).get("paths", {}).items():
        route = route.removeprefix("/api/v1")
        key = tuple("{}" if s.startswith("{") else s for s in route.strip("/").split("/"))
        out.setdefault(key, set()).update(m.upper() for m in item if m.upper() in METHODS.split("|"))
    return out


def segment_fits(asked: str, has: str) -> bool:
    if asked == has or asked == "{}" or has == "{}":
        return True
    if "{}" not in asked:
        return False
    # a segment built from a word and a value (`audit{}`: a query put after the word)
    return re.fullmatch(".*".join(re.escape(part) for part in asked.split("{}")), has) is not None


def route_found(routes: dict[tuple[str, ...], set[str]], path: str, method: str | None) -> bool:
    """Whether the server has this route. A path that ends in `/`, or one with no method that is the start of a route (a base that the caller completes), needs only the start."""
    path = path.split("?", 1)[0]
    open_end = path.endswith("/")
    asked = path.strip("/").split("/")
    for has, methods in routes.items():
        if len(has) == len(asked) and not open_end and all(segment_fits(a, h) for a, h in zip(asked, has)):
            if method is None or method in methods:
                return True
        elif len(has) > len(asked) and (open_end or method is None) and all(segment_fits(a, h) for a, h in zip(asked, has)):
            return True
    return False


def client_routes(text: str, relative: bool, firsts: set[str]) -> list[tuple[str, str | None]]:
    """The routes a source text writes: (path after `/api/v1`, method or None when the call does not name it)."""
    found: list[tuple[str, str | None]] = []
    for line in text.split("\n"):
        for match in re.finditer(STRING, line):
            literal = match.group(1) if match.group(1) is not None else match.group(2)
            literal = INTERPOLATION.sub("{}", literal)
            if "/api/v1/" in literal:
                path = literal[literal.index("/api/v1/") + len("/api/v1"):]
                # prose that names a route (a help text) is not a call
                if literal.index("/api/v1/") and " " in literal[: literal.index("/api/v1/")]:
                    continue
            elif relative and re.match(r"/[a-z]", literal) and re.split(r"[/?{]", literal[1:])[0] in firsts:
                path = literal
            else:
                continue
            if re.search(r"\s", path.split("?", 1)[0]):
                continue
            before, after = line[: match.start()], line[match.end():]
            named = re.search(r'"(' + METHODS + r')"\s*,\s*(?:[\w.]*(?:format!\()?)$', before) or re.match(r'\s*,\s*(?:method:\s*)?"(' + METHODS + r')"', after)
            method = named.group(1) if named else None
            found.append((path, method))
    return found


def check_routes(workspace: Path) -> list[Finding]:
    routes = openapi_routes(workspace)
    if routes is None:
        return []
    firsts = {key[0] for key in routes}
    out: list[Finding] = []
    for name, (folders, relative) in sorted(CLIENTS.items()):
        seen: set[tuple[str, str | None]] = set()
        for folder in folders:
            base = workspace / name / folder
            for path in sorted(base.rglob("*")) if base.is_dir() else []:
                rel = path.relative_to(workspace / name).as_posix()
                if path.suffix not in CODE_FILES or NOT_SOURCES.search(rel) or not path.is_file():
                    continue
                for asked, method in client_routes(code_of(path), relative, firsts):
                    if (asked, method) in seen or route_found(routes, asked, method):
                        continue
                    seen.add((asked, method))
                    out.append(Finding("routes", name, "ERROR", f"{rel} asks for {method or 'the route'} /api/v1{asked}, which is not in docs/openapi.json of EH3D-SERVER"))
    return out


#: The copies of the settings contract of the server kept by its clients: a whole copy (compared as text) or a header generated from it (compared by the SHA-256 it records).
CONTRACT_COPIES = (
    ("EH3D-STUDIO", "src/data/settings-contract.json"),
    ("EH3D-ANDROID-CONTROL", "app/src/main/assets/settings-contract.json"),
    ("EH3D-IOS-CONTROL", "Sources/Eh3dCore/Resources/settings-contract.json"),
    ("EH3D-NODE-HMI-GUI", "core/settings_contract_gen.hpp"),
    ("EH3D-NODE-BUNGARD-HMI", "core/settings_contract_gen.hpp"),
)


def check_settings(workspace: Path) -> list[Finding]:
    source = workspace / "EH3D-SERVER" / "docs" / "settings-contract.json"
    if not source.is_file():
        return []
    wanted = source.read_bytes().replace(b"\r\n", b"\n")
    digest = hashlib.sha256(wanted).hexdigest()
    out: list[Finding] = []
    for name, rel in CONTRACT_COPIES:
        path = workspace / name / rel
        if not (workspace / name).is_dir():
            continue
        if not path.is_file():
            out.append(Finding("settings", name, "ERROR", f"{rel}, its copy of the settings contract, is not there"))
        elif rel.endswith(".json"):
            if path.read_bytes().replace(b"\r\n", b"\n") != wanted:
                out.append(Finding("settings", name, "ERROR", f"{rel} is not docs/settings-contract.json of EH3D-SERVER (tools/sync_settings_contract.py --write)"))
        else:
            recorded = re.search(r"sha256 of the document: ([0-9a-f]{64})", path.read_text(encoding="utf-8", errors="replace"))
            if recorded is None or recorded.group(1) != digest:
                out.append(Finding("settings", name, "ERROR", f"{rel} was not generated from the settings contract that EH3D-SERVER has now (tools/gen_settings_contract.py)"))
    return out


HEAD_NODE = "EH3D-NODE-BUNGARD-AUX"


def check_nodes(workspace: Path) -> list[Finding]:
    """What the server asks the node of the drill head for is in its firmware. The other BUNGARD node is reached by its binary link, not by routes of its panel."""
    server, node = workspace / "EH3D-SERVER" / "src", workspace / HEAD_NODE
    if not server.is_dir() or not node.is_dir():
        return []
    out: list[Finding] = []

    def error(text: str) -> None:
        out.append(Finding("nodes", HEAD_NODE, "ERROR", text))

    firmware = "\n".join(code_of(p) for folder in ("main", "core") for p in sorted((node / folder).rglob("*")) if p.suffix in (".cpp", ".hpp"))
    registered = {(m.group(1), m.group(2)) for m in re.finditer(r'\{\s*"(/[^"]*)"\s*,\s*HTTP_(' + METHODS + r')\b', firmware)}
    # the modules that talk to that node (the pick-and-place nodes are other boards)
    asked_of_node = [code_of(p) for p in sorted(server.glob("*.rs")) if p.name != "pnp_nodes.rs" and re.search(r"\bhead::|^//! The node of the drill head", p.read_text(encoding="utf-8", errors="replace"), re.M)]
    text = "\n".join(line for code in asked_of_node for line in code.split("\n") if ".route(" not in line)
    paths = re.findall(r'"((?:/api/(?!v1/|version|printer|job|files)(?=[a-z])|/stream)[^"\s]*)"', text)
    if not paths:
        error("no request of EH3D-SERVER to the node was found: the check no longer reads the server's code")
        return out
    for literal in sorted(set(paths)):
        path, _, query = literal.partition("?")
        methods = set(re.findall(r'"(' + METHODS + r')"\s*,\s*"' + re.escape(literal) + '"', text))
        have = {m for p, m in registered if p == path}
        if not have:
            error(f"EH3D-SERVER asks for {path} and the firmware registers no such route")
        for method in sorted(methods - have) if have else []:
            error(f"EH3D-SERVER sends {method} {path} and the firmware takes {', '.join(sorted(have))}")
        for word in re.findall(r"(?:^|&)([a-z_]+)=", query):
            if f'"{word}"' not in firmware:
                error(f"EH3D-SERVER sends {word}= to {path} and the firmware never reads it")
    if '"Authorization"' not in firmware:
        error("EH3D-SERVER sends the token in the Authorization header and the firmware never reads it")
    reads = re.search(r"^fn level_and_ceiling\b.*?^\}", text, re.M | re.S)
    answer = re.search(r"std::string json_light\(.*?^\}", firmware, re.M | re.S)
    if reads is None or answer is None:
        error("the fields of the light (level_and_ceiling of the server, json_light of the node) were not found")
        return out
    for field in re.findall(r'\.get\("(\w+)"\)', reads.group(0)):
        if f'\\"{field}\\":' not in answer.group(0):
            error(f"EH3D-SERVER reads {field} of the answer of /api/light and the firmware does not write it")
    return out


CHECKS = {"routes": check_routes, "settings": check_settings, "nodes": check_nodes, "manifests": check_manifests, "paths": check_paths, "versions": check_versions, "ports": check_ports, "tools": check_tools, "constants": check_constants, "templates": check_templates, "translations": check_translations}


def allowed(allow_file: Path) -> set[tuple[str, str]]:
    out: set[tuple[str, str]] = set()
    if allow_file.is_file():
        for raw in allow_file.read_text(encoding="utf-8").splitlines():
            line = raw.split("#", 1)[0].split()
            if len(line) >= 2:
                out.add((line[0], line[1]))
    return out


def run(workspace: Path, only: str | None = None, strict: bool = False, allow_file: Path | None = None) -> tuple[bool, list[Finding]]:
    skip = allowed(allow_file or HERE.parent / "docs" / "suite_contract_allow.txt")
    found: list[Finding] = []
    for name, check in CHECKS.items():
        if only and name != only:
            continue
        found += [f for f in check(workspace) if (f.check, f.repo) not in skip]
    failed = any(f.level == "ERROR" or strict for f in found)
    return not failed, found


class UsageParser(argparse.ArgumentParser):
    """An argument parser that ends a wrong use with exit code 2, as docs/CONVENTIONS.md says for the command-line tools of the suite."""

    def error(self, message: str):
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: error: {message}\n")


def main(argv: list[str] | None = None) -> int:
    parser = UsageParser(description="Checks that the repositories of the suite fit each other.")
    parser.add_argument("--workspace", type=Path, default=HERE.parents[1], help="the folder that holds the repositories (default: the one that holds this one)")
    parser.add_argument("--only", choices=sorted(CHECKS), help="run a single check")
    parser.add_argument("--strict", action="store_true", help="warnings fail too")
    parser.add_argument("--write-map", action="store_true", help="put the newest published release of each repository (the manifest version when it has no tag) in the Release column of SUITE_MAP.md and stop (nothing else of the map changes)")
    args = parser.parse_args(argv)
    # A finding may quote a title in any language, and a console or a pipe of Windows (cp1252 with `python -I`) cannot write it: write UTF-8.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if not repos(args.workspace):  # a wrong or empty folder must not look like a healthy suite
        print(f"no repository of the suite (an EH3D-* folder with eh3d.project.json) in {args.workspace}", file=sys.stderr)
        return 2
    if args.write_map:
        changed = write_map(args.workspace)
        for line in changed:
            print(line)
        print(f"SUITE_MAP=WRITTEN rows={len(changed)}")
        return 0
    ok, found = run(args.workspace, args.only, args.strict)
    for f in found:
        print(f)
    print(f"SUITE_CONTRACT={'PASS' if ok else 'FAIL'} repositories={len(repos(args.workspace))} findings={len(found)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
