# Raising a version and publishing a release

While GitHub is not used, a release is made and checked on the computer and kept in the `dist` folder of the repository: [LOCAL_WORK.md](LOCAL_WORK.md) says the steps that replace the ones of this page that ask GitHub.

Three scripts of this repository do the mechanical part. They are Python with no dependencies and run on Windows and Linux. They find the repositories next to this one; `--workspace FOLDER` says where they are when they are elsewhere, and a path can be given instead of a name.

## The version number: the odometer

Every number of the version goes from 0 to 9 and carries to the one before it: `0.0.9` becomes `0.1.0`, never `0.0.10`. Three numbers reach `0.7.9`; the next one is `0.8.0.0`, and from there four numbers: `0.8.0.9` becomes `0.8.1.0`, `0.8.9.9` becomes `0.9.0.0`, `0.9.9.9` becomes `1.0.0.0`. `bump_version.py` accepts only the version the odometer gives, unless `--explicit` is passed.

## Step by step

1. **Put the entries in the CHANGELOG.** Every change of the repository is one line under `## [Unreleased]` of its `CHANGELOG.md`, in English. A release is meant to hold at least 5 entries.
2. **See what would change.**

   ```
   python tools/bump_version.py EH3D-SERVER next "Title of the version" --dry-run
   ```

   It writes nothing and prints the changes of every file (`next` is the version of the odometer; a version can be written instead).
3. **Raise the version.**

   ```
   python tools/bump_version.py EH3D-SERVER next "Title of the version"
   ```

   It writes the new version in the manifest (`eh3d.project.json`), `Cargo.toml` and `Cargo.lock`, `package.json` and `package-lock.json`, `pyproject.toml` and the `__version__` mirror, `versionName` of the Gradle files (`versionCode` goes up by one), `MARKETING_VERSION` of `project.yml` (the build number goes up by one), the file named by `native_version`, the badge and the "Version" row of the eight README files, and it turns the `[Unreleased]` entries into `## [X.Y.Z] - Title`. The line ends (CRLF or LF) of each file stay as they were.
   It refuses to start, and writes nothing, when a file that should carry the version is missing or holds another version (`--fix-drift` overwrites the other versions on purpose). When it has written, it reads everything again and fails if any place differs from the manifest: that is the check that a package never carries an old number inside.
4. **Build what the version goes into** (firmware, APK, package) *after* the bump, and look in the result for the new number.
5. **Commit, push, and wait for the CI** of that commit.
6. **Check that everything is ready.**

   ```
   python tools/prerelease_check.py EH3D-SERVER
   ```

   It prints `OK`, `WARN`, `SKIP` or `FAIL` for the versions of all the files, the CHANGELOG, the eight README files (the status table with the same lights), the git tree (clean, nothing unpushed), the repository's own `ci_validate`, and the GitHub Actions runs of the commit (they must exist and be green; without `gh` it says it skipped them). It publishes nothing. `--no-ci` does not ask GitHub; `--allow-short` accepts a CHANGELOG section with fewer than 5 entries.
7. **Take the notes of the release.**

   ```
   python tools/release_notes.py EH3D-SERVER --check
   python tools/release_notes.py EH3D-SERVER --notes > notes.md
   python tools/release_notes.py EH3D-SERVER --title
   ```

   `--check` fails when the CHANGELOG has no section for the version of the manifest or `[Unreleased]` still holds entries. Fewer than 5 entries exits with 3 and a warning (`--allow-short` accepts it). Then publish with `gh release create vX.Y.Z --title "<the title>" --notes-file notes.md <files>`; the scripts do not publish.

## The packages of the services, and signing them

Two repositories publish the packages that the update helper of the CM5 installs (see [UPDATING.md](UPDATING.md)):

* **EH3D-SERVER:** the workflow `release-binaries.yml` builds `eh3d-server-<version>-linux-<arch>.tar.gz` (after a smoke test of the built binary) and its `.sha256`.
* **EH3D-STUDIO:** the workflow `release-dist.yml` builds `eh3d-studio-<version>.tar.gz` and its `.sha256`.

The version inside the package is the one the odometer gave: raise it (step 3) **before** the workflow builds, and look in the result for the new number, because a package built with an old number inside makes the page say the update was not done.

**The signing step.** A machine that has a file of allowed signers (`/etc/eh3d-update.signers`) installs only a package that has a signature next to it. So, after the workflow has published the package and before anybody updates a machine:

1. Download the package of the release to a machine that has the private key of releases (the key is only for signing releases and never lives on a server).
2. Sign it: `ssh-keygen -Y sign -f <private key of releases> -n eh3d-release <package>.tar.gz`. This makes `<package>.tar.gz.sig`.
3. Upload the `.sig` to the same release (`gh release upload vX.Y.Z <package>.tar.gz.sig`). Sign the package of the server and the package of Studio, each in its own release.
4. Check that the helper accepts it (`ssh-keygen -Y verify` with the signers file) before telling anybody to update.

A release without the `.sig` is refused by every machine that turned the check on. Nothing in the workflows signs for you: the owner signs with the key of releases after the workflow has published the package (the server 0.1.1 and Studio 0.1.0 are signed this way), and the private half never leaves the machine of the owner. The steps for making a key are in `docs/DEPLOY.md` of EH3D-SERVER.


## Signing the binaries of the desktop programs

The workflow `release-binaries.yml` of every desktop program publishes each file with its `.sha256`, and nothing signs for you: the owner signs after the workflow has published, with the key of releases, the same way as the packages of the services.

1. Download the files of the release to the machine that has the private key of releases (`gh release download vX.Y.Z --repo JuanenRac/<repository>`).
2. Sign each binary: `ssh-keygen -Y sign -f <private key of releases> -n eh3d-release <file>`. This makes `<file>.sig`.
3. Upload the `.sig` files to the same release (`gh release upload vX.Y.Z <file>.sig`).
4. Check them before telling anybody to download: `python tools/verify_release.py --repo <repository> --signers allowed_signers` (the signers file is the one on [RELEASE_KEY.md](RELEASE_KEY.md)), or `--all` for the eighteen programs that publish binaries (it prints which ones it checks). It checks every sum and every signature, a binary without a `.sig` is a failure, and so is a file that nothing vouches for or one that the record names and the release does not hold. A release also carries its record, `eh3d-release.json`, with its `.sig` ([RELEASE_KEY.md](RELEASE_KEY.md)): the signing helper writes and signs it with the other files. Publish them in the same step, never add a file to a published release without signing a new record, and use `--version` to say which version a folder of downloads has to be. The updaters and this tool refuse a later version that has no record.

## When to publish

A release is meant to hold **at least 5 entries** under `[Unreleased]`; `release_notes.py --check` exits with 3 when there are fewer, and `--allow-short` accepts it for an emergency. Raise the version by batches, not for each change: the odometer carries (`0.0.9` becomes `0.1.0`), and every release is a GitHub release with its notes, not only a tag. The documents (README files in eight languages, the changelog, the counts of tests and the status table) are brought up to date in the same step as the version.

## Other reports

* `python tools/readme_staleness.py [REPOSITORY ...] [--all]` says which sections of a translated README are older than the English one. It is informative and never fails.
* `python tools/vendored_tools_report.py --write docs/VENDORED_TOOLS_REPORT.md` writes the list of the scripts in `tools/` that nothing uses (see `docs/VENDORED_TOOLS_REPORT.md`). It deletes nothing.

## What the scripts do not do

* They do not change a dependency version that points at another repository of the suite (`version = "..."` next to a `path = "..."`): that number is the version of the other repository.
* They only look for `package.json` and `package-lock.json` in the root of the repository, and raise the number only in the `[package]` / `[workspace.package]` of the `Cargo.toml` files (a crate of a workspace whose version differs is left alone).
* They do not build, tag or publish.
