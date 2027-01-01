# Conventions of the repositories

* **The manifest.** Each repository has an `eh3d.project.json` with the fields the validators require (`schema_version`, `ecosystem`, `name`, `version`, `role`, `stack`, `technologies`, `deployment_target`, `maturity`, `family`, `parent`, `build`, `notes` and `native_version`). `native_version` says in which file and with which pattern the repository keeps its own version, and the check fails when it differs from the manifest. Optional fields are `service`, `components`, `evidence`, `hardware_bound`, `depends_on` (schema 1.1) and `binary`: the file name of the executable the repository builds (for example `"binary": "eh3d-server"`; letters, digits, dot, dash and underscore, no folder and no path, and without a platform suffix such as `.exe` unless the program is only built for that platform). A program with several executables names the main one; the others are not listed. The parser of EH3D-UPDATER accepts the field and keeps it, so a tool can find the program of a repository without guessing from its `Cargo.toml`.
* **The check.** `python -I tools/ci_validate.py` verifies the manifest, the versions, the changelog, the licence, the eight README files and that no private reference is in a public file. The same check runs in CI.
* **The README files.** Eight languages (English, Spanish, French, Italian, German, Chinese, Japanese and European Portuguese), with the same structure, so a heading appears in the same order in all of them.
* **Honesty about maturity.** A repository says what runs and what has only been tested on a computer; `scaffolding` means the first steps.
* **Commits** are written in English, small and about one thing.
* **The shared tools.** `tools/ci_validate.py` (and the status lights, the drawers of the pictures and the other tools that every repository carries) is changed only in this hub, never in a copy. A repository that needs its own data does not edit the code: it puts it in `tools/ci_config.json` (for example `{"skip_dirs": ["local-data", "re"]}`, the folders the scan for forbidden words skips). Every change of a shared tool raises the number of the `# canonical: EH3D-DOCS tools N` line of its header (`sync_shared_tools.py --lock` refuses new code under an old number, `docs/vendored.lock` records both and `--check` tells a copy with another number). For `ci_validate.py` it raises `TOOLS_VERSION` too; each copy carries that line and the validator prints it as `tools=N` in its last line (`CI_VALIDATION=PASS project=... version=... tools=N`). To carry a change: run `python -I tools/sync_shared_tools.py` here to see who differs, then, one repository at a time, `python -I tools/sync_shared_tools.py --write --only ci_validate.py --repo <REPOSITORY>` (it refuses to overwrite a copy that has changes not committed; `--check` never writes and is not accepted together with `--write` or `--lock`), run `python tools/ci_validate.py` in that repository and commit it ("Use the shared validator of the suite") before going to the next; a repository whose check fails for a reason of its own content is fixed there first. `python -I tools/suite_contract.py --only tools` lists the repositories that are behind.
* **Headers of authorship.** `tools/headers.py --write` never writes a file whose comments name another holder or another licence: it lists it. A file of a third party outside the folders it already leaves alone goes in `"third_party_files"` of `tools/ci_config.json`.

## Exit codes of the command-line tools

Every command-line tool of the suite (the scripts of `tools/` of every repository, the Updater, the programs with a console mode) ends with one of these codes, so a script or a CI job can tell what happened without reading the text:

| Code | Meaning |
|---|---|
| `0` | Done, nothing to say. |
| `1` | Not done: a check that was not passed (it found an error, a limit was passed), or something could not be read or written. |
| `2` | Wrong use: an option or an argument that does not exist, does not make sense or is missing. It is also the code that `argparse` ends a wrong option with. |
| `3` | Done, with warnings. An option such as `--strict` may turn the warnings into `1`. |
| `10` | Done, and there is something to do (the Updater's `check` ends with it when an update is available). |

Any other code is not part of the convention; a tool that must tell more says it in its last line (for example `SUITE_CONTRACT=PASS ...`), as the checks of this hub do. `--help` ends with `0`.

The convention changed: a check that was not passed used to end with `2` in some programs, a wrong use with `64` (the code `EX_USAGE` of the BSD `sysexits`) or with `1`, and warnings with `2`. A script that tests a program of the suite by its code has to be read again against this table. `python -I tools/exit_conventions.py` reads every command of `tools/` and reports the ones that differ (a literal code outside the table; a `--help` that does not end with 0; a wrong option that does not end with 2), and the unit tests run it. The scripts of this hub follow the table: a wrong use that used to end with `64` ends with `2`, and the warning of `release_notes.py` that used to end with `2` ends with `3`. The tools that are copied into every repository (`ci_validate.py`, `status_lights.py`, `make_structure.py`, `make_architecture.py`, `universal_readme_check.py`) are changed only with a new tools version, so their differences are listed in the tool as known and not changed here.

**What differs today in other repositories** (written down, not changed): the copies of the shared tools (see above) are left as they are; `ELECTRO-HOBBY-3D-UPDATER` passes on the code of the updater it runs, ends `versions` and `pins` with `2` when something is behind and a `--preview` that the chosen ecosystem lacks with `64`, but its parser ends a wrong option with `2`; `EH3D-UPDATER` ends with `1` on every error, `10` for `check` and `0` otherwise, and its parser ends a wrong option with `2`.

### The Rust programs

The programs written in Rust follow the same table, and each one adopts it in its own version.

| Program | Codes |
|---|---|
| `eh3d-autolevel`, `eh3d-gerberview`, `eh3d-isocam`, `eh3d-stencilcam`, `eh3d-tools`, `eh3d-launcher`, `eh3d-vision`, `eh3d-camdebug`, `phoenix-laser`, `phoenix-cad`, `phoenix-pnp`, `phoenix-cnc`, `drillpro-plan` and `routepro-plan` | `0` done; `1` a check that was not passed or a failure of the work (a file that cannot be read, a limit passed); `2` a wrong use. `eh3d-camdebug` ends with `3` when it only has warnings. A heightmap that is in doubt is a check that was not passed: `1`, and the reason is told in the message, never in a number of its own. |
| `eh3d-phoenix-cli` (the PCB program, `phoenix`) | `0` done; `1` a check that was not passed or a failure of the work; `2` a wrong use; `3` when an import is written with something left out or approximated (`altium-import`, `eagle-import`, `kicad-legacy-import`, `ipc2581 --to-board`, `odb-import`). |
| Every other program of the suite (for example `eh3d-server`) | Not changed to this table yet. `eh3d-server` ends with `0` for a clean stop, `1` when it could not start or serve and `2` for a configuration option that does not make sense, which already is a wrong use. |

How a program chooses a code: a check that was not passed, no output written or an input that was refused is `1`; an option or an argument that does not exist, does not make sense or is missing is `2`; the output exists but something the user asked for is missing from it (a skipped pad, an ignored macro) is `3`, and `--strict` may turn it into `1`; "there is something to do" (`10`) is for programs that look for updates. A script that chains several programs can then treat `3` as a warning to show and `1` and `2` as a stop. A program that reads only the words of an error message to tell a wrong use from a failure can end a wrong use with `1` when the message is not one it knows; the contract job of the suite can check the `2` of every program by running its binary with an option that does not exist.

## Codes of errors and diagnostics

A reader or a container that refuses something returns a diagnostic with a **stable code**, an opaque string made of a prefix, a family and a number: `EH3D-PKG-010`, `PHOENIX-UNITS-002`. The common shape is the `eh3d-diagnostic` crate of EH3D-COMMON (a code, a severity of `info`, `warning` or `error`, a category, an English message, where it happened and arguments), and its JSON form is stable.

* **The prefix says who owns the registry:** `EH3D-` for the shared pieces of the suite and `PHOENIX-` for the electronic design project. A code never changes its meaning and is never reused; a new reason gets a new number.
* **Each prefix has its own registry,** not the crate: `registry/EH3D-PKG.md` of this repository lists `EH3D-PKG-001` to `EH3D-PKG-026` (the container and the branches of an `.eh3d` project) and `registry/EH3D-ID.md` lists `EH3D-ID-001` and `EH3D-ID-002` (the object identity), each with a test that keeps it in agreement with the container crate. The PHOENIX programs keep their families (`PHOENIX-UNITS-`, `PHOENIX-JSON-`, `PHOENIX-EAGLEBIN-`, `PHOENIX-KIT-`, `PHOENIX-CAD-` and the rest) in their own repositories; where each family is listed is in [ERROR_CODES.md](ERROR_CODES.md).
* **Codes and field names are never translated;** an interface translates by the key `diag.<code>` and fills in the arguments.
* The refusals of the HTTP API of EH3D-SERVER are a different, older kind: short lower-case words (`outside_course`, `spindle_limit`) listed in the catalog `src/errors.rs`, mirrored in `docs/error-codes.json` and given a sentence in the eight languages by Studio.
* The readers of EH3D-CORE-LIBS use short names for their diagnostics (`units-missing`, `number-too-large`), listed in `docs/DIAGNOSTICS.md` of that repository.

## The build text of a program

A program that shows or reports its own version (an About window, a bug report, the updater) reads it from a small JSON text embedded in its binary, not from a file beside it, the network or the clock. The layout, the rules and the codes `EH3D-BUILD-001` to `EH3D-BUILD-008` are in `eh3d_common::build` (EH3D-COMMON, `docs/BUILD.md`):

```json
{"schema":1,"repo":"EH3D-DRILLPRO","version":"0.1.6","commit":"1a2b3c4","kind":"release"}
```

* `repo` is the name of the repository, `version` the version of the manifest (three or four numbers), `commit` the abbreviated commit or `null`, and `kind` is `release`, `ci` or `dev`.
* A program makes it with `eh3d_common::embedded_build!()`; a `build.rs` gives the commit through `EH3D_BUILD_COMMIT`, and the workflow that builds a release gives `EH3D_BUILD_KIND=release`. A build that sets neither is a `dev` build with no commit.
* A program of another language (a node, an app) writes the same text with the same keys and the same order; it does not add keys, because the reader refuses them.

## Names

These are the names the suite uses today. Nothing is renamed to make them fit: a name that differs is written here as it is, and a new repository follows the first column.

| What | Convention | Examples |
|---|---|---|
| Repository | `EH3D-` and the name in capitals, words separated by `-`. A board of the suite is `EH3D-NODE-<NAME>`. The updater of the whole family is the exception, `ELECTRO-HOBBY-3D-UPDATER`. | `EH3D-SERVER`, `EH3D-NODE-BUNGARD-HMI` |
| Manifest `name` | The name of the repository, exactly (the validators and the Updater compare it with the folder). | `EH3D-DRILLPRO` |
| Rust package | The repository in lower case; a repository that is only a set of libraries names each crate `eh3d-<what it does>`. | `eh3d-server`, `eh3d-common` |
| Executable | Lower case, words separated by `-`; new ones start with `eh3d-`. Today several programs have a shorter name that people know (`drillpro`, `routepro`, `phoenix-cnc`, `bungard-gui`) and some abbreviate (`eh3d-camdebug`, `eh3d-gerberview`, `eh3d-lasercam`, `eh3d-pnp`, `eh3d-tools`, `eh3d-vision`, `eh3d-launcher`). The manifest field `binary` says which one a repository builds. | `eh3d-server`, `drillpro` |
| npm package | Lower case with the same prefix; the folder and the package are not required to match the repository. | `eh3d-studio` |
| Python package | Lower case with `-` on PyPI-style names and `_` for the import. | `eh3d-updater`, `eh3d_updater` |
| System service | The executable name. | `eh3d-server` |
| Tag and release | `v` and the version of the manifest, with three or four numbers; the tag is made on the commit that carries that version. | `v0.0.7`, `v0.8.0.1` |
| Branch | `main` is the only long-lived branch; a working branch says what it does, in lower case with `-`. | `main`, `fix-port-parsing` |
| Configuration file | Lower case, one concern per file, the extension `.cfg` for `key = value` files and `.json` for structured data; the repository keeps an `.example` copy and the real file is not committed. | `server.cfg`, `machine.cfg`, `hmi.cfg`, `head.cfg` |
| Names the system reserves | On Windows a file cannot be called `aux`, `con`, `nul`, `prn`, `com1` and the like, with or without extension; a node that would be called `aux` uses `head.cfg` for its configuration. | `head.cfg` |
| README | `README.md` in English and `README_<code>.md` with the three letters `spa`, `fra`, `ita`, `deu`, `zho`, `jpn`, `por`; the codes of the languages are in `docs/suite.json`. | `README_por.md` |
