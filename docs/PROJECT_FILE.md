# The `.eh3d` project: one file for the whole design

A project of the suite can be one file with the extension `.eh3d`: a ZIP archive with one branch for each program, so the board, the case, the print, the laser and milling work and the assembly travel together and each can tell when what it was made from has changed. This page is the summary that the repositories link to. The format is defined in [`docs/FORMAT_EH3D.md`](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/FORMAT_EH3D.md) of EH3D-COMMON, with the decisions in `docs/adr/0002-eh3d-project-container.md` and `docs/adr/0003-eh3d-attachments.md`; the code is the crate `eh3d-project`, on top of `eh3d-container`.

The older package `.eh3dproj` (the job of a machine: layers, toolpaths and vision) is not replaced. It lives inside an `.eh3d` file as the branch `manufacturing/` and comes out byte for byte.

## Branches

| Branch | What is in it | Who writes it |
|---|---|---|
| `pcb/`, `cad/`, `cnc/`, `laser/`, `pnp/`, `drillpro/`, `routepro/`, `stencilcam/`, `gerberviewer/`, `isocam/` and the like | the work of one program | that program only |
| `manufacturing/` | a `.eh3dproj` package, the job of the machines | the program that prepares the job |
| `common/`, `docs/project/`, `attachments/` | what belongs to the project as a whole | any program |
| `docs/<program>/` | the documentation of a program | that program |
| `x-<name>/` | an extension of somebody else | nobody of the suite: kept, never read |

* A program writes only its own branch. A branch it does not know is kept byte for byte.
* A branch built from another one records the content hash its source had. When the source changes, the derived branch is **out of date**: a warning (`EH3D-PKG-019`), never an error, and no program rewrites the branch of another.
* The codes are `EH3D-PKG-001` to `EH3D-PKG-033`; `019` and `027` to `033` are warnings and the others refusals ([registry](../registry/EH3D-PKG.md)).

## The modules every program shares

| Module of `eh3d-project` | What it holds |
|---|---|
| `appbranch` | what a program does with its branch: save, open, import with the original and a report, take from another branch, list, extract |
| `manufacturing` | reading the job of a project and keeping what a program makes from it |
| `suiteview`, `suitetext` | what a window shows and asks about a project, and its words in the eight languages |
| `attachments` | the attached files |

Two crates beside it serve the same files: `eh3d-filekind`, the one classification of a file and of its danger, and `eh3d-attachpanel`, the panel «Attachments» of the windows.

Before a settings file goes into a project the program asks `suiteview::sets_key` whether it gives a value to a credential, because a project is a file that is passed on.

## Who uses it today

| Program | What it does with a project | State |
|---|---|---|
| EH3D-PHOENIX-CAD | the branch `cad/`; makes a box round the board that the branch `pcb/` describes | released |
| EH3D-GERBERVIEWER | opens the job and keeps the picture in its branch | released |
| EH3D-DRILLPRO | plans the drill layers of the job and keeps the plans in its branch | released in 0.2.2 |
| EH3D-STENCILCAM | turns the paste layers of the job into stencils kept in its branch | released in 0.1.3 |
| EH3D-PHOENIX-PCB | the branch `pcb/`, with the outline of the board for EH3D-PHOENIX-CAD (`pcb/outline2d.json`) | released in 0.1.7 |
| EH3D-PHOENIX-CNC, EH3D-PHOENIX-LASER | their branch, from the command line and from the File menu of the window | released in 0.2.4 and 0.1.7 |
| EH3D-PHOENIX-PNP | the branch `pnp/`, from the command line; its window opens the project for the attachments | released in 0.1.5 |
| EH3D-ISOCAM, EH3D-ROUTEPRO | read the layers of the job and keep their results in their branch | released in 0.1.7 and 0.1.9 |
| EH3D-PHOENIX-3DP | the branch `3dp/`, from the command line and from the Project panel of the window | released in 0.1.0 |
| EH3D-SERVER, with EH3D-STUDIO and the phone applications | lists the project files of one folder of the server and their branches, read only (below) | released in EH3D-SERVER 0.3.6 |
| EH3D-SERVER with EH3D-STUDIO | reads and writes the branches of manufacture of a project kept in the server, off by default ([fabrication guide](guides/FABRICATION.md)) | released in EH3D-SERVER 0.4.7 |

The box round the board has only been tried with boards made up by tests. The windows of the programs have been seen on a screen; what they do with a project was not checked item by item there.

## The list of projects and branches for the server and the clients

The module `projectlist` of `eh3d-project` (EH3D-COMMON, since 0.5.0) writes the answer that EH3D-SERVER gives and that EH3D-STUDIO and the phone applications draw. It has been tried with test files only.

* **Two calls, read only:** `GET /api/v1/folder-projects` (the `.eh3d` files that are directly in the folder that the setting `project_folder` of `server.cfg` names, by name, at most 500, then `truncated`) and `GET /api/v1/folder-projects/{id}/branches`. With the setting empty the list is off (`409 project_folder_off`). A login needs the role of viewer and the scope `projects:read`, and every such login sees the whole folder. No write goes through the list and no content of any file is in the answer.
* **The shape:** the schema `eh3d.project-list/1`. A project is `file`, `name`, `id`, `branches` (`id`, `app`, `format`, `app_version`, `files`, `hash`, `codes`) and `warnings`, or `file` and `error` (`code`, `message`) when it could not be read; one project that cannot be read never stops the list. A client refuses a schema it does not know.
* **The notes are codes**, not words: `unknown`, `sealed`, `encrypted`, `signed` and `out_of_date`. Each client says them in its own eight languages, so a new note does not need a new text in the server. A branch that is encrypted is listed without being opened: the list asks for no password.
* **Names are text:** they come from files, are cut and carry no control character, and are shown as text, never as markup or as a path.

## Attachments

Any file can be attached to a project: data sheets, manuals, office documents, drawings, video, sound or anything else. They are in the shared branch `attachments/`, stored once under the SHA-256 of their content and linked to the pieces of the design that use them (designator, value, or part number with or without manufacturer), or kept only as a link with its address and hash.

* Programs, scripts, documents with macros, compressed archives and pages that can run code are accepted, marked as dangerous and taken out only when a person agrees; a kind the suite does not know asks for the same agreement. Nothing is run, opened or downloaded by itself, and no name from outside becomes a path.
* One attachment may be up to 1 GiB (setting `attachments.max_mb`, 1 to 4096, 1024 by default) and the whole project stays under 4 GiB. A large file is stored in parts, so a program that knows nothing of attachments still opens the project and keeps them.
* From the command line: `eh3d-project attach`, `attach-link`, `attachments`, `extract-attachment`, `attachment-links` and `detach`.

**The panel.** `eh3d-attachpanel` ([`docs/ATTACHMENTS_PANEL.md`](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/ATTACHMENTS_PANEL.md) of EH3D-COMMON) is what a window shows: the list, attaching a file or a link (also by dropping it on the panel), the links to parts, extracting and removing with a confirmation, and the viewer beside the list. A program passes it the lines of its settings that start with `attachments.` or `viewer.`; the limits come from the settings of the person, never from a file inside a project.

**State:** released in EH3D-COMMON 0.3.4. EH3D-PHOENIX-CNC mounts the panel since 0.2.4, EH3D-PHOENIX-LASER since 0.1.7 and EH3D-PHOENIX-PNP since 0.1.5.

## The viewer of attachments

The crate `eh3d-viewer` ([`docs/VIEWER.md`](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/VIEWER.md) of EH3D-COMMON) shows an attachment inside a program: PDF pages with zoom and search (drawn by PDFium, built without a script engine or XFA, pinned by version and SHA-256 and loaded only from the folder of the program), pictures, text, Markdown, tables of values, and the text and tables of office documents. A dangerous file shows only its warning until the person confirms, and a program or a script is never launched.

| Setting | Default | Meaning |
|---|---|---|
| `viewer.max_attachment_mb` | 1024 | largest attachment shown, opened or saved |
| `viewer.max_pdf_mb` | 256 | largest PDF shown inside |
| `viewer.max_image_mb` | 64 | largest picture file shown |
| `viewer.max_text_mb` | 2 | bytes of a text file shown; the rest is cut |
| `viewer.max_office_mb` | 128 | largest office document previewed |

**State:** released in EH3D-COMMON 0.3.4 and reached through the panel of attachments. No person has used it on a screen. PDFium reads the document inside the process of the program, not in a separate sandbox.

## Security

Integrity (SHA-256 of every file, and of every branch) is always there. It detects damage; it does not say who wrote the file. Everything else is optional and off by default.

* **Signatures** of a branch or of the project with Ed25519 (since EH3D-COMMON 0.3.2): `eh3d-project keygen` and `sign`, and `verify --pubkey`. Keys are always files outside the project and are never written into it. `keygen` puts a new secret key under a password of at least 12 characters, asked twice at the terminal or read with `--password-stdin`; `--no-password` makes one without, and `eh3d-project protect-key KEYFILE` puts a password on a file that has none. Whoever can change a file can also remove a signature, so a program that depends on signatures requires them.
* **Seal** read-only and **audit log**: done.
* **Encryption** of a branch (since EH3D-COMMON 0.5.0): `eh3d-project encrypt-branch FILE BRANCH` seals the content of every file of the branch under a password of at least 12 characters (XChaCha20-Poly1305 with a key made by Argon2id), and `decrypt-branch FILE BRANCH (--out DIR | --in-place)` opens it. The names and sizes of the files stay visible, and so does the preview picture of the project unless `--remove-preview` is given (`encrypt-branch` says so). A password is never taken from the command line, and a lost one cannot be recovered. No independent review has been made.
