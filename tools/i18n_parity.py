#!/usr/bin/env python3
# =============================================================================
# EH3D-DOCS - tools/i18n_parity.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Checks the parity of the eight languages in the texts of the repositories next to this one.

    python tools/i18n_parity.py [--workspace FOLDER] [--repo NAME ...] [--settings FILE] [--no-untranslated]

It reads the versioned files of every repository and finds the texts in these shapes:

* one file per language in a folder (`en.json`, `en.tsv`, `en.lproj/*.strings`): the same keys in all of them;
* an object of JSON or a dictionary of Python keyed by the codes of the languages;
* a row of a table in the source code with the eight texts one after the other (`["Open", "Abrir", ...]`);
* the arms of a `match` of Rust on the language (`Lang::En => "..."`).

It fails on a missing key or language, on an empty text, on a text that keeps the English sentence and on `{...}` or `%s` markers that differ
from the English ones. The words that are the same on purpose are listed in tools/i18n_parity.json. It never writes. Exit code: 0 when all is
well, 1 when something is not, 2 for a wrong use.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = ROOT / "tools" / "i18n_parity.json"
LANGS = ("en", "es", "de", "fr", "it", "ja", "zh", "pt")
ALIASES = {
    "en": "en", "eng": "en", "es": "es", "spa": "es", "de": "de", "deu": "de", "fr": "fr", "fra": "fr", "it": "it", "ita": "it",
    "ja": "ja", "jpn": "ja", "zh": "zh", "zho": "zh", "zh-hans": "zh", "zh_hans": "zh", "pt": "pt", "por": "pt", "pt-pt": "pt", "pt_pt": "pt",
}
SECOND_ORDER = ("en", "es", "it", "de", "fr", "pt", "zh", "ja")
CPP_SUFFIXES = (".hpp", ".cpp", ".h")
SOURCE_SUFFIXES = (".rs", ".ts", ".tsx", ".kt", ".swift", *CPP_SUFFIXES)
DATA_SUFFIXES = (".json", ".tsv", ".strings", ".py")
_CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
_MARKER = re.compile(r"\{[^{}\s\"']*\}|%(?:\d+\$)?[-0-9.]*(?:l|ll|z)?[sdiuf@](?![A-Za-z])")


class Finding(NamedTuple):
    repo: str
    where: str
    kind: str
    detail: str

    def line(self) -> str:
        return f"{self.repo}/{self.where}: {self.kind}: {self.detail}"


class Settings(NamedTuple):
    min_words: int = 3
    same_allowed: frozenset = frozenset()
    skip_paths: tuple = ()
    ignore: tuple = ()


def load_settings(path: Path) -> Settings:
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return Settings(
        int(data.get("min_words", 3)),
        frozenset(data.get("same_allowed", [])),
        tuple(re.compile(pattern) for pattern in data.get("skip_paths", [])),
        tuple(re.compile(pattern) for pattern in data.get("ignore", [])),
    )


def markers(text: str) -> Counter:
    """The markers of a text. A named or numbered one may be written twice by a language, so it counts once; `{}` and `%s` count each."""
    found = Counter(_MARKER.findall(text.replace("{{", "").replace("}}", "")))
    for marker in found:
        if marker.startswith("{") and not marker.startswith(("{}", "{:")):
            found[marker] = 1
    return found


_TEST_MODULE = re.compile(r"^[ \t]*#\[cfg\(test\)\]\s*(?:pub(?:\([^)]*\))?\s+)?mod\s+\w+\s*\{", re.M)


def untranslated(english: str, other: str, settings: Settings) -> bool:
    """True when `other` is the English sentence itself. Short names (units, formats, products) are not judged."""
    if other != english or english in settings.same_allowed:
        return False
    plain = _MARKER.sub(" ", english)
    return len(re.findall(r"(?<![\w./_-])[a-z]{2,}(?![\w./_-])", plain)) >= settings.min_words


def compare(repo: str, where: str, texts: dict[str, str], settings: Settings, missing: bool = True) -> list[Finding]:
    """The findings of one sentence in its languages. `texts` maps a language to its sentence."""
    out: list[Finding] = []
    if missing:
        absent = [lang for lang in LANGS if lang not in texts]
        if absent:
            out.append(Finding(repo, where, "missing", ", ".join(absent)))
    english = texts.get("en")
    if not any(value.strip() for value in texts.values()):
        return out
    empty = [lang for lang, value in texts.items() if not value.strip()]
    if empty:
        out.append(Finding(repo, where, "empty", ", ".join(empty)))
    if english is None:
        return out
    wrong = [lang for lang, value in texts.items() if value.strip() and markers(value) != markers(english)]
    if wrong:
        out.append(Finding(repo, where, "markers", f"{', '.join(wrong)} differ from en {english!r}"))
    same = [lang for lang, value in texts.items() if lang != "en" and untranslated(english, value, settings)]
    if same:
        out.append(Finding(repo, where, "untranslated", f"{', '.join(same)} keep {english!r}"))
    return out


# --- source code -------------------------------------------------------------------------------------------------------------------------------

_TOKEN = re.compile(
    r"""(?P<comment>//[^\n]*|/\*.*?\*/)
      |(?P<raw>\br(?P<hashes>\#*)"(?P<rawbody>.*?)"(?P=hashes))
      |(?P<triple>\"\"\"(?P<triplebody>.*?)\"\"\")
      |(?P<string>"(?:\\.|[^"\\])*")
      |(?P<char>'(?:\\u\{[0-9a-fA-F]+\}|\\.|[^'\\\n])')
      |(?P<word>\w+)
      |(?P<punct>=>|::|\S)""",
    re.S | re.X,
)
_SINGLE = re.compile(r"'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`", re.S)
_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "'": "'", "\\": "\\", "`": "`", "0": "\0"}


def unescape(body: str) -> str:
    def replace(match: re.Match) -> str:
        escaped = match.group(1)
        if escaped[0] == "\n":
            return ""
        if escaped[0] == "u" and len(escaped) > 1:
            return chr(int(escaped.strip("u{}"), 16))
        return _ESCAPES.get(escaped, "\\" + escaped)

    return re.sub(r"\\(u\{[0-9a-fA-F]+\}|u[0-9a-fA-F]{4}|\r?\n\s*|.)", replace, body, flags=re.S)


def tokens(text: str, script: bool):
    """(kind, value, line) of every token that is not a comment. `script` reads '...' and `...` as strings (TypeScript)."""
    position, line, last = 0, 1, 0
    while position < len(text):
        if script and text[position] in "'`":
            match = _SINGLE.match(text, position)
            if match:
                line += text.count("\n", last, position)
                last = position
                yield "string", unescape(match.group(0)[1:-1]), line
                position = match.end()
                continue
        match = _TOKEN.search(text, position)
        if not match:
            return
        if script:
            quote = re.compile(r"['`]").search(text, position, match.start() + 1)
            if quote and match.group("comment") is None and match.start() >= quote.start() and _SINGLE.match(text, quote.start()):
                position = quote.start()
                continue
        position = match.end()
        kind = match.lastgroup
        if kind == "comment":
            continue
        line += text.count("\n", last, match.start())
        last = match.start()
        value = match.group(0)
        if kind == "raw":
            yield "string", match.group("rawbody"), line
        elif kind == "triple":
            yield "string", match.group("triplebody"), line
        elif kind == "string":
            yield "string", unescape(value[1:-1]), line
        else:
            yield kind, value, line


class Group(NamedTuple):
    opener: str
    line: int
    items: list  # a list of lists of tokens and groups


def tree(source: str, script: bool = False) -> Group:
    """The nesting of brackets of the source, each split at its commas."""
    stack = [Group("", 1, [[]])]
    for kind, value, line in tokens(source, script):
        if kind == "punct" and value in "([{":
            group = Group(value, line, [[]])
            stack[-1].items[-1].append(group)
            stack.append(group)
        elif kind == "punct" and value in ")]}":
            if len(stack) > 1:
                stack.pop()
        elif kind == "punct" and value in ",;":
            stack[-1].items.append([])
        else:
            stack[-1].items[-1].append((kind, value, line))
    return stack[0]


def literal(item: list) -> str | None:
    """The text of an item that is one literal (also `"a".into()`, `format!("a")`, `& "a"`, adjacent literals of C++)."""
    rest = list(item)
    while rest and isinstance(rest[0], tuple) and rest[0][1] == "&":
        rest.pop(0)
    if len(rest) >= 3 and all(isinstance(part, tuple) for part in rest[:2]) and rest[0][1] in ("format", "concat", "String") and rest[1][1] == "!":
        inner = rest[2]
        return literal(inner.items[0]) if isinstance(inner, Group) else None
    text = []
    while rest and isinstance(rest[0], tuple) and rest[0][0] == "string":
        text.append(rest.pop(0)[1])
    if not text:
        return None
    tail = [part[1] for part in rest if isinstance(part, tuple)]
    if tail and not (tail[0] == "." and len(tail) > 1 and tail[1] in ("into", "to_string", "to_owned")):
        return None
    return "".join(text)


def groups(group: Group):
    yield group
    for item in group.items:
        for part in item:
            if isinstance(part, Group):
                yield from groups(part)


def rows(source: str, order: list[str], script: bool = False) -> list[tuple[int, dict[str, str]]]:
    """(line, texts) of every row of eight texts and of every match on the language; a row of seven is given with its first text only."""
    found, plain, arms, short = [], [], [], []
    test_module = _TEST_MODULE.search(source)
    if test_module:  # the tests of a module of Rust are at its end and hold wrong tables on purpose
        source = source[: test_module.start()]
    for group in groups(tree(source, script)):
        texts = [value for value in (literal(item) for item in group.items) if value is not None]
        if len(texts) == 9 and re.fullmatch(r"[\w.-]*", texts[0]):
            texts = texts[1:]
        if len(texts) == 8:
            row = (group.line, texts)
            if any(_CJK.search(text) for text in texts):
                found.append(row)
            elif group.opener != "(" and texts[0].strip():
                plain.append(row)
        elif len(texts) == 7 and group.opener != "(" and sum(bool(_CJK.search(text)) for text in texts) >= 2:
            short.append((group.line, texts))
        match: dict[str, str] = {}
        for item in group.items:
            values = [part[1] if isinstance(part, tuple) else "" for part in item]
            if "=>" not in values:
                continue
            arrow = values.index("=>")
            names = [ALIASES.get(value.lower()) for index, value in enumerate(values[:arrow]) if index and values[index - 1] == "::"]
            text = literal(item[arrow + 1 :])
            if text is not None and len(names) >= 1 and all(names):
                for name in names:
                    match[name] = text
        if "en" in match and len(match) >= 3:
            arms.append((group.line, match))
    if len(found) >= 3:
        found += plain  # in a file of tables, the rows that have no Japanese or Chinese letter are rows too
    order = order_of(found, order)
    return [(line, dict(zip(order, texts))) for line, texts in sorted(found, key=lambda row: row[0])] + arms + [(line, {"short": texts}) for line, texts in short]


def order_of(found: list[tuple[int, list[str]]], order: list[str]) -> list[str]:
    """The order of the columns. Where the file does not declare it, the column that holds the kana says which of the two orders of the suite it is."""
    if order != list(LANGS):
        return order
    votes = Counter(index for _line, texts in found for index, text in enumerate(texts) if re.search(r"[\u3040-\u30ff]", text))
    return list(SECOND_ORDER) if votes[SECOND_ORDER.index("ja")] > votes[LANGS.index("ja")] else order


def short_row(repo: str, where: str, texts: list[str], cpp: bool, settings: Settings) -> list[Finding]:
    """A row of seven. In C++ the eighth column is filled with nothing; elsewhere the English sentence is kept apart and only the markers are compared."""
    if cpp:
        return [Finding(repo, where, "missing", f"a row of seven texts, {texts[0]!r}")]
    keyed = dict(zip(("en", "de", "fr", "it", "ja", "zh", "pt"), texts))
    return [finding for finding in compare(repo, where, keyed, settings, missing=False) if finding.kind != "untranslated"]


def column_order(source: str) -> list[str]:
    """The order of the columns of the tables: the variants of `enum Lang`, or a list of codes; else en, es, de, fr, it, ja, zh, pt."""
    enum = re.search(r"\benum\s+(?:class\s+)?Lang\b[^{]*\{(.*?)\}", source, re.S)
    if enum:
        body = re.sub(r"//[^\n]*|#\[[^\]]*\]", "", enum.group(1))
        names = [ALIASES.get(word.lower()) for word in re.findall(r"\b([A-Za-z]+)\b\s*(?:=\s*\d+)?\s*(?:,|$)", body.strip())]
        if sorted(name or "" for name in names) == sorted(LANGS):
            return names
    listed = re.search(r"\[\s*" + r"\s*,\s*".join([r"""["'](\w\w)["']"""] * 8) + r"\s*,?\s*\]", source)
    if listed and sorted(listed.groups()) == sorted(LANGS):
        return list(listed.groups())
    return list(LANGS)


# --- data files --------------------------------------------------------------------------------------------------------------------------------


def language_map(value: dict) -> dict[str, object] | None:
    """The object as {language: value} when its keys are codes of languages (English and two more at least), else None."""
    mapped = {}
    for key, entry in value.items():
        code = ALIASES.get(str(key).lower())
        if code is None:
            return None
        mapped[code] = entry
    return mapped if "en" in mapped and len(mapped) >= 3 else None


def walk_data(repo: str, where: str, value: object, settings: Settings, path: str = "") -> list[Finding]:
    out: list[Finding] = []
    if isinstance(value, dict):
        mapped = language_map(value)
        if mapped and all(isinstance(entry, str) for entry in mapped.values()):
            return compare(repo, f"{where}:{path}", mapped, settings)
        if mapped and all(isinstance(entry, dict) for entry in mapped.values()):
            keyed = {lang: {str(k): v for k, v in entry.items() if isinstance(v, str)} for lang, entry in mapped.items()}
            if any(keyed.values()):
                return compare_keyed(repo, f"{where}:{path}", keyed, settings)
        for key, entry in value.items():
            out += walk_data(repo, where, entry, settings, f"{path}.{key}" if path else str(key))
    elif isinstance(value, list):
        for index, entry in enumerate(value):
            out += walk_data(repo, where, entry, settings, f"{path}[{index}]")
    return out


def compare_keyed(repo: str, where: str, tables: dict[str, dict[str, str]], settings: Settings) -> list[Finding]:
    """The findings of a set of tables {language: {key: text}}."""
    out: list[Finding] = []
    absent = [lang for lang in LANGS if lang not in tables]
    keys = sorted(set().union(*tables.values()))
    # in the apps the key is the Spanish sentence itself, so there is no table of Spanish
    if absent == ["es"] and any(" " in key for key in keys):
        absent = []
    if absent:
        out.append(Finding(repo, where, "missing", f"no table for {', '.join(absent)}"))
    for key in keys:
        short = f"{where} {key!r}"
        lacking = [lang for lang, table in tables.items() if key not in table]
        if lacking:
            out.append(Finding(repo, short, "missing", ", ".join(lacking)))
        out += compare(repo, short, {lang: table[key] for lang, table in tables.items() if key in table}, settings, missing=False)
    return out


def python_values(source: str) -> list[tuple[int, object]]:
    """(line, value) of every literal dictionary of a Python file that is keyed by languages."""
    found: list[tuple[int, object]] = []
    stack: list[ast.AST] = [ast.parse(source)]
    while stack:
        node = stack.pop()
        if isinstance(node, ast.Dict):
            keys = [key.value for key in node.keys if isinstance(key, ast.Constant) and isinstance(key.value, str)]
            if len(keys) == len(node.keys) and language_map(dict.fromkeys(keys)):
                try:
                    found.append((node.lineno, ast.literal_eval(node)))
                    continue
                except (ValueError, TypeError):
                    pass
        stack.extend(ast.iter_child_nodes(node))
    return sorted(found, key=lambda entry: entry[0])


def table_of(path: Path, text: str) -> dict[str, str]:
    """The keys and texts of a file of one language."""
    if path.suffix == ".json":
        data = json.loads(text)
        return {k: v for k, v in data.items() if isinstance(v, str)} if isinstance(data, dict) else {}
    if path.suffix == ".strings":
        return {unescape(k): unescape(v) for k, v in re.findall(r'^\s*"((?:\\.|[^"\\])*)"\s*=\s*"((?:\\.|[^"\\])*)"\s*;', text, re.M)}
    pairs = (line.split("\t") for line in text.splitlines() if line and not line.startswith("#"))
    return {cells[0]: cells[1] if len(cells) > 1 else "" for cells in pairs}


def language_of_file(path: Path) -> tuple[str, str] | None:
    """(language, group) when the file is the table of one language."""
    if path.suffix == ".strings" and path.parent.suffix == ".lproj":
        code = ALIASES.get(path.parent.stem.lower())
        return (code, f"{path.parent.parent.as_posix()}/*.lproj/{path.name}") if code else None
    if path.suffix in (".json", ".tsv"):
        code = ALIASES.get(path.stem.lower())
        return (code, f"{path.parent.as_posix()}/*{path.suffix}") if code else None
    return None


# --- repositories ------------------------------------------------------------------------------------------------------------------------------


def versioned(folder: Path) -> list[str]:
    """The files of the repository: the ones git has, or all of them when it is not a clone."""
    if (folder / ".git").exists():
        done = subprocess.run(["git", "-C", str(folder), "ls-files", "-z"], capture_output=True, timeout=60, check=True)
        return [name for name in done.stdout.decode("utf-8").split("\0") if name]
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())


def check_repository(folder: Path, settings: Settings) -> list[Finding]:
    repo, out = folder.name, []
    files = [name for name in versioned(folder) if not any(pattern.search(name) for pattern in settings.skip_paths)]
    sources = [name for name in files if name.endswith(SOURCE_SUFFIXES)]
    orders: dict[str, list[str]] = {}
    contents: dict[str, str] = {}
    for name in sources + [name for name in files if name.endswith(DATA_SUFFIXES)]:
        try:
            contents[name] = (folder / name).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as error:
            out.append(Finding(repo, name, "unreadable", type(error).__name__))
    for name in sources:
        order = column_order(contents.get(name, ""))
        if order != list(LANGS):
            orders[name] = order
    shared = Counter(tuple(order) for order in orders.values()).most_common(1)
    fallback = list(shared[0][0]) if shared else list(LANGS)
    tables: dict[str, dict[str, dict[str, str]]] = {}
    for name, text in contents.items():
        path = Path(name)
        try:
            if name.endswith(SOURCE_SUFFIXES):
                for line, texts in rows(text, orders.get(name, fallback), script=path.suffix in (".ts", ".tsx")):
                    if "short" in texts:
                        out += short_row(repo, f"{name}:{line}", texts["short"], path.suffix in CPP_SUFFIXES, settings)
                    else:
                        out += compare(repo, f"{name}:{line}", texts, settings)
            elif (split := language_of_file(path)) is not None:
                tables.setdefault(split[1], {})[split[0]] = table_of(path, text)
            elif path.suffix == ".json":
                out += walk_data(repo, name, json.loads(text), settings)
            elif path.suffix == ".py":
                for line, value in python_values(text):
                    out += walk_data(repo, f"{name}:{line}", value, settings)
        except (ValueError, SyntaxError) as error:
            out.append(Finding(repo, name, "unreadable", type(error).__name__))
    for where, by_language in sorted(tables.items()):
        if "en" in by_language and len(by_language) >= 3 and any(by_language.values()):
            # a file of names (one line per language) is not a table of texts: its keys are the codes themselves
            out += compare_keyed(repo, where, by_language, settings)
    return [finding for finding in out if not any(pattern.search(finding.line()) for pattern in settings.ignore)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--workspace", type=Path, default=ROOT.parent, help="the folder with the repositories (default: the one of this clone)")
    parser.add_argument("--repo", action="append", help="check only this repository (may be repeated)")
    parser.add_argument("--settings", type=Path, default=SETTINGS, help="the file of settings (default: tools/i18n_parity.json)")
    parser.add_argument("--no-untranslated", action="store_true", help="do not report the texts that keep the English sentence")
    args = parser.parse_args(argv)
    if not args.workspace.is_dir():
        parser.error(f"{args.workspace} is not a folder")
    if args.repo:
        folders = [args.workspace / name for name in args.repo]
        absent = [folder.name for folder in folders if not folder.is_dir()]
        if absent:
            parser.error(f"not in the workspace: {', '.join(absent)}")
    else:
        folders = sorted(folder for folder in args.workspace.iterdir() if folder.is_dir() and folder.name.startswith("EH3D-"))
    if not folders:
        parser.error(f"no EH3D-* folder in {args.workspace}: nothing would be looked at")
    try:
        settings = load_settings(args.settings)
        findings = [finding for folder in folders for finding in check_repository(folder, settings)]
    except (OSError, ValueError, re.error, subprocess.SubprocessError) as error:
        print(f"I18N_PARITY=FAIL {error}", file=sys.stderr)
        return 1
    if args.no_untranslated:
        findings = [finding for finding in findings if finding.kind != "untranslated"]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    for finding in findings:
        print(finding.line())
    print(f"I18N_PARITY={'FAIL' if findings else 'PASS'} repositories={len(folders)} findings={len(findings)}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
