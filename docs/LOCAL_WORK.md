# Working without GitHub

The suite is developed, released and updated on the computers of its maintainer, without GitHub, until it has a server of its own. This page says where a release lives, how one is made, how a computer is updated from it and how the builds are run. What needs GitHub (the CI, the published releases, the dashboard) is described in the other pages and waits; nothing of it was removed.

Nothing on this page has been tried on a machine of the workshop: the updaters and the tools are tested on a computer, with releases made by their own tests.

## Where a release lives: the `dist` folder

Each repository keeps its releases in its own `dist` folder, one folder per version:

```
EH3D-SERVER/
  dist/
    release-0.3.3/
      eh3d-release.json          the record: repository, version, and every file with its architecture, size and SHA-256
      eh3d-release.json.sig      its signature
      eh3d-server-0.3.3-linux-aarch64.tar.gz
      eh3d-server-0.3.3-linux-aarch64.tar.gz.sha256
      eh3d-server-0.3.3-linux-aarch64.tar.gz.sig
      ...
```

* **A release is the folder, whole.** Programs have a package per system, a node has its firmware images, the Android app its APK (signed by the record), a library the archives of its sources.
* **`dist` is never cleaned.** A published version is not overwritten and not deleted; a build of a variant (another board, an unsigned test) goes in a folder of its own whose name is not `release-X.Y.Z`, so no updater takes it for a release.
* **Nothing that matters stays only in a build folder.** What was compiled and is worth keeping is copied to `dist` with its SHA-256.
* `dist` is not part of git: copy it with the repository when you move or back up the work.

A **folder of releases** is what the updaters read: either the folder that holds the repositories side by side (`<folder>/<repository>/dist/release-X.Y.Z`), or a copy of only the releases, on a network share or on a server (`<folder>/<repository>/release-X.Y.Z`).

## Making a release

1. The changes are already in `[Unreleased]` of the `CHANGELOG.md`, one line each ([RELEASING.md](RELEASING.md)).
2. Raise the version: `python tools/bump_version.py <repository> next "Title"`.
3. Build **after** the bump, through the local build queue (below), and look for the new number inside what was built.
4. Commit as `Release X.Y.Z` and make the annotated tag `vX.Y.Z`.
5. Put the packages in `dist/release-X.Y.Z`, with a `.sha256` for each, sign each one with the key of releases (`ssh-keygen -Y sign -n eh3d-release`), then write the record and sign it ([RELEASE_KEY.md](RELEASE_KEY.md)).
6. Check it, without any network:

   ```
   python tools/verify_release.py --repo <repository> --dist <folder of releases> --signers allowed_signers
   python tools/verify_release.py --all --dist <folder of releases> --signers allowed_signers
   ```

   It takes the newest release of each repository and checks every sum, every signature, the record and the version.

## Updating a development PC from the releases

**EH3D-UPDATER** takes releases from a folder of releases by default. It copies a release into a staging folder, checks the signature of the record, the size and SHA-256 of every file and the signature of every package, unpacks it into its own install folder and only then switches to it. Earlier versions are kept.

```
eh3d-updater --cli source --packages-root <folder of releases>
eh3d-updater --cli status
eh3d-updater --cli install EH3D-PHOENIX-PCB
eh3d-updater --cli update EH3D-PHOENIX-PCB --preview
eh3d-updater --cli update EH3D-PHOENIX-PCB
```

* **It never goes down a version unasked.** An older one is installed only with `--version X.Y.Z --allow-downgrade`; `restore-backup <project>` goes back to the one that was in use before.
* **It never installs over a source checkout:** an install folder with a `.git` in it is refused.
* The settings are in `~/.eh3d_updater_settings.json`: `update_source` (`packages`, the default, or `github`), `packages_root`, `packages_install_dir` (by default `~/EH3D-Apps`), `packages_arch`, `packages_max_unpacked_mb` and `release_signers_file`.

**ELECTRO-HOBBY-3D-UPDATER** also works from the local repositories by default: `electro-hobby-3d-updater install-updaters` installs each of the four updaters from its repository at exactly the commit it pins, and `versions` and `pins` read the local repositories. `"update_source": "github"` in its settings file goes back to GitHub.

## Updating the server and the phones

The CM5 does not need GitHub either, once it runs a server that takes uploads (EH3D-SERVER 0.3.4 on, with its switches turned on by an administrator; both are off by default):

* the files of a release of the server or of Studio are uploaded on the Updates page of Studio and installed by the update helper, which always asks for the signature;
* the files of a release of the Android app are uploaded the same way and offered to the phones.

The first installation of such a server is done by hand (`docs/DEPLOY.md` of EH3D-SERVER). The iPhone app cannot be installed this way.

## Building without the CI

Every build and every heavy test goes through **one queue on the computer**, so that two of them do not stop it: the queue has a fixed number of places, a heavy build (a Rust program, an Android app, a firmware, a container) takes two and a light check takes one, and the others wait their turn. The result of a build is copied to `dist`.

Without the CI nothing checks a commit by itself: run the validator of the repository (`python -I tools/ci_validate.py`) and its tests before each commit, and say in the CHANGELOG what was only checked and not built or run.

## When GitHub, or a server of our own, comes back

* `update_source` set to `github` brings back the old way of both updaters; a mirror set with `source_base_url` is used as before.
* The pins of one repository on another (`SIBLING_REFS` in the workflows, the pins of ELECTRO-HOBBY-3D-UPDATER) name commits that exist only locally: push the repositories in the order of their dependencies ([RELEASE_CHAIN.md](RELEASE_CHAIN.md)) before running a workflow.
