# The server and its clients

[English](SERVER_AND_CLIENTS.md) · [Español](SERVER_AND_CLIENTS_spa.md) · [Deutsch](SERVER_AND_CLIENTS_deu.md) · [Français](SERVER_AND_CLIENTS_fra.md) · [Italiano](SERVER_AND_CLIENTS_ita.md) · [日本語](SERVER_AND_CLIENTS_jpn.md) · [中文](SERVER_AND_CLIENTS_zho.md) · [Português](SERVER_AND_CLIENTS_por.md)

EH3D-SERVER keeps users, machines and jobs, runs jobs on the machines and tells every client how they go. It is optional. **It has been tested against a simulator; no machine has been run through it, and it has not been installed on a real CM5 as these pages describe.** The reference documents are in that repository: `docs/DEPLOY.md` (install), `docs/API.md` (behaviour), `docs/openapi.yaml` (routes) and `docs/AUTH.md` (logins).

## 1. Start it

Take the package for your system ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY.md)) or build it beside EH3D-DRILLPRO and EH3D-ROUTEPRO with `cargo build --release`. Copy `server.cfg.example` to `server.cfg` and start `eh3d-server`. By default it listens on `127.0.0.1:18200`: **only this computer can reach it**. `eh3d-server --check` verifies the settings without starting.

To install it as a service on a Raspberry Pi CM5 from a release, follow [the server on a CM5](../tutorials/TUTORIAL_SERVER_ON_CM5.md).

## 2. Make the administrator

While the server has no user it prints a set-up code on its console.

```bash
curl -X POST http://127.0.0.1:18200/api/v1/setup -H "content-type: application/json" \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
```

The web panel (below) does the same from a form. Roles: a **viewer** reads; an **operator** also prepares, starts and confirms jobs (stopping a machine is open to every login, step 5); an **administrator** also manages users, tokens and machines.

## 3. Add a machine

A machine says how to reach it, with `connection.kind`:

| Kind | What it is | Jobs |
|---|---|---|
| `demo` | a simulator | drilling, routing, G-code |
| `node` | a Bungard CCD through EH3D-NODE-BUNGARD (address and token of the node) | drilling, routing |
| `grbl` | a GRBL controller on a serial port of the server's computer; needs a server built with `--features serial` (the release packages are built with it) | G-code |

Start with `demo`. A job is first kept **ready**; it never starts by itself. When it waits for a question (a tool change, a confirmation before the spindle or laser goes on) somebody answers it.

## 4. The web panel (EH3D-STUDIO)

Unpack the Studio package into a folder, set `studio_dir` in `server.cfg` to that folder and restart. Open the address of the server in a browser (`http://127.0.0.1:18200/`).

## 5. Stations: who may start a machine

With `auth_start_needs_station` on (the default), only a login made at a **registered station** starts, confirms, resumes or authorizes a job of a machine that moves; every other login is treated as a phone. An administrator registers a station in the Stations card of the Security page of Studio (or with `POST /api/v1/auth/stations`); its key, which begins `eh3dst_`, is shown once. **Every login may stop a machine**, whatever its role or station. The phone apps offer the stop to every login too: the button that stops every machine and the stop of a machine or of its job. The one exception is a machine of a plugin with no stop route of its own, whose job only an operator can cancel; the app then sends a viewer to the stop of every machine.

## 6. Programs of the computer

Make a token for each program (`POST /api/v1/tokens`; shown once; it lasts 90 days unless you say otherwise). A program that starts machine jobs needs the scope `jobs:start` by name.

In DRILLPRO, ROUTEPRO and BUNGARD-GUI write in the machine file:

```text
connection = server
server_address = 192.0.2.10:18200
server_token = TOKEN
server_machine = ID-OF-THE-MACHINE
```

Other programs (ISOCAM, STENCILCAM, AUTOLEVEL, CAM-DEBUGGER, PHOENIX programs) have their own `server_address`, `server_token` and `server_machine` settings, mostly to keep results on the server or to send jobs. Their READMEs list the settings.

## 7. Phones and touch screens

* **EH3D-ANDROID-CONTROL**: type the server's address and port 18200 and sign in. It shows the machines and jobs, stops a job (asked twice), prepares jobs and answers questions. An early version was installed and tried on one phone; no version has been tried against a real server.
* **EH3D-IOS-CONTROL**: the same rules, ported; the app has not been built or run.
* **EH3D-NODE-BUNGARD-HMI and EH3D-NODE-HMI-GUI**: touch screens that are clients of the server; their firmware has not run on a module.

By default phones cannot start a machine (step 5).

## 8. Reaching it from other computers

Set `listen = 0.0.0.0:18200` or turn on `network_open`, after making the administrator from the server's own computer. The server does not do HTTPS itself: put a proxy in front of it (`docs/DEPLOY.md` of EH3D-SERVER, section HTTPS) and keep it inside your own network or a VPN. Without HTTPS, passwords travel in clear text. Do not open it to the internet.

## 9. Optional things, all off by default

Watching 3D printers read only (`printers_enabled`), the pick-and-place nodes (`pnp_nodes_enabled`), updates from Studio (`updates_dir`), announcing the server on the network (`mdns_announce`). `server.cfg.example` describes every key, and Studio draws them with their risk. Back up `data_dir`: it is the whole memory of the server.
