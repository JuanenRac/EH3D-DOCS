# Installing a release and checking the download

[English](INSTALL_AND_VERIFY.md) · [Español](INSTALL_AND_VERIFY_spa.md) · [Deutsch](INSTALL_AND_VERIFY_deu.md) · [Français](INSTALL_AND_VERIFY_fra.md) · [Italiano](INSTALL_AND_VERIFY_ita.md) · [日本語](INSTALL_AND_VERIFY_jpn.md) · [中文](INSTALL_AND_VERIFY_zho.md) · [Português](INSTALL_AND_VERIFY_por.md)

## What a release holds

| File | What it is |
|---|---|
| the package | a program (`.zip` for Windows, `.tar.gz` for Linux and macOS), a firmware image (`.bin`), the Android app (`.apk`), the pages of Studio or a source archive |
| `<package>.sha256` | the SHA-256 of that package: it shows that the file arrived whole |
| `<package>.sig` | an OpenSSH signature of that package: it shows who made it (the Android app has none of its own, the record signs it) |
| `eh3d-release.json` | the record: the repository, the version and every file with its architecture, size and SHA-256 |
| `eh3d-release.json.sig` | the signature of the record |
| `SHA256SUMS` | in many releases, not in all: the SHA-256 of the other files of the release in one list |

Each package has its own `.sha256`, and the record lists them all. `SHA256SUMS` is not signed: like a `.sha256` it shows only that a file arrived whole, so it does not replace the check of the signatures below. Releases published before the record existed have only the `.sha256` and `.sig` of each file.

## Which package

| You have | Take the file that ends in |
|---|---|
| Windows 64 bits (32 bits) | `windows-x86_64.zip` (`windows-x86.zip`) |
| Linux on a PC | `linux-x86_64.tar.gz` |
| Linux on a CM5 or other ARM 64 | `linux-aarch64.tar.gz` (published for the server) |
| macOS on Apple silicon (Intel) | `macos-arm64.tar.gz` (`macos-x86_64.tar.gz`) |
| a node or touch screen | `-complete.bin` for the first flash by cable, `-app.bin` for an update from the node's panel; the name also says which board (`s3-eth`, `s3-wifi`, `p4`) |

Not every repository publishes every system. DRILLPRO and ROUTEPRO also publish `console` packages that run in a terminal.

## Check it

1. Put the package and the four other files in one folder.
2. Save the public key of the releases as a file called `allowed_signers`. The line to save, and its fingerprint, are in [RELEASE_KEY.md](../RELEASE_KEY.md). Take it from this repository, not from the folder you downloaded.
3. The easy way, with Python and `ssh-keygen`, from a copy of this repository:

```bash
python tools/verify_release.py --dir path/to/folder --signers allowed_signers
```

`VERIFY_RELEASE=PASS` (exit code 0) means that every file in the folder is vouched for: it matches its `.sha256`, its `.sig` is a good signature of the key and it agrees with the signed record. A file that nothing vouches for (one added to the folder, or a folder inside it) is named and fails. A file that the record names and is not in the folder is only a `WARNING` with `--dir`, and fails with `--repo` and `--all`. Exit code 1 means that something is wrong and each line says what; 2 is a wrong use.

4. By hand, on Linux or macOS:

```bash
sha256sum -c PACKAGE.sha256          # macOS: shasum -a 256 -c PACKAGE.sha256
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
```

On Windows PowerShell, which has no `<` redirection:

```powershell
(Get-FileHash .\PACKAGE -Algorithm SHA256).Hash
Get-Content .\PACKAGE.sha256
cmd /c "ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE"
```

The answer must be `Good "eh3d-release" signature`. Then open `eh3d-release.json` and check that it names the repository and the version you wanted, and your file with its SHA-256. If anything does not match, do not run the file.

The signature is checked by you, not by the operating system: it is not a Windows or macOS code-signing certificate.

## Install

A desktop program needs no installer: unpack the archive into a folder of your own and run the program inside. Keep the files of the folder together (some packages carry a library for PDF files, configuration examples or guides beside the program).

* **Server and web panel**: [SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS.md) and `docs/DEPLOY.md` of EH3D-SERVER.
* **Android app**: check the folder as above, then install the `.apk` allowing installation from that source. An update installs over the old app only when both are signed with the same Android key.
* **iPhone app**: there is no package to install; it has to be built on a Mac with Xcode, and it has never been built or run as a whole app.
* **Node firmware**: [NODES_AND_SAFETY.md](NODES_AND_SAFETY.md). No image has been run on a board.

## Updates

How the CM5, a development PC and the modern interface are updated is in [UPDATING.md](../UPDATING.md), and working from a folder of releases without GitHub in [LOCAL_WORK.md](../LOCAL_WORK.md). None of these has updated a real installation yet.
