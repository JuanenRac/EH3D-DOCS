# Exit codes and troubleshooting

[English](TROUBLESHOOTING.md) · [Español](TROUBLESHOOTING_spa.md) · [Deutsch](TROUBLESHOOTING_deu.md) · [Français](TROUBLESHOOTING_fra.md) · [Italiano](TROUBLESHOOTING_ita.md) · [日本語](TROUBLESHOOTING_jpn.md) · [中文](TROUBLESHOOTING_zho.md) · [Português](TROUBLESHOOTING_por.md)

## Exit codes of the command-line tools

| Code | Meaning |
|---|---|
| `0` | done |
| `1` | not done: a check found something or could not decide, or a file could not be read or written |
| `2` | wrong use: an unknown option or command, or something missing |
| `3` | done with warnings (for example `eh3d-camdebug`, or an import of `phoenix` that left something out) |
| `10` | there is something to do (the updater: an update is available) |

Not every program follows the table yet; [CONVENTIONS.md](../CONVENTIONS.md) lists the differences. **Read the last lines of the output**, which say what failed. In a script, treat any code other than 0 (and 3, if warnings are acceptable to you) as a stop.

## Programs

| What you see | Cause and what to do |
|---|---|
| A build fails because a folder `EH3D-...` is missing | Clone that repository beside this one ([GETTING_STARTED.md](GETTING_STARTED.md)) |
| A drill file is refused: no number format | The file does not say how its numbers are written. Check with the program that made it and give `--drill-format` (`mils`, `inch-2.4-tz`, `inch-2.4-lz`, `metric-3.3-tz`, `metric-3.3-lz`); a wrong choice moves holes |
| An error names a line of a settings file | An unknown, repeated or out-of-range key: fix that line |
| `check` or `simulate` ends with 1 but lists no problem | The result is inconclusive: part of the file could not be looked at |
| The output file already exists | Several programs never write over a file: choose another name or give the `--force` or `--overwrite` option if the program has it |
| The job runs but no machine moves | There is no machine file, or `connection = demo`: that is the simulator |
| Empty squares instead of Chinese or Japanese text | Install a CJK font |
| No window on Linux | A window needs X11 or Wayland; over SSH use the `console` version of DRILLPRO or ROUTEPRO |
| A project says it is out of date | The job changed after the result was made: make the result again |

## Server

Errors of the API are `{"error": "code", "detail": "..."}`.

| What you see | Cause and what to do |
|---|---|
| Other computers cannot connect | By default it listens on this computer only: see `listen` and `network_open` |
| It exits with 1 at start | The port is taken or the data folder cannot be opened |
| It exits with 2 | A setting or a file failed the check: run `eh3d-server --check` |
| `403 https_required` | The client is not on a private network: use the HTTPS proxy |
| `429 throttled` | Too many wrong passwords: wait |
| `403 forbidden` / `forbidden_scope` | The role is too low / the token lacks the scope |
| A phone or a new browser cannot start a job | It is not a registered station ([SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS.md)) |
| `409 machine_busy` | One job at a time on a machine |
| `422 wrong_machine` | That kind of job cannot go to that kind of connection |
| `409 question_changed` | The job now asks something else: read it again and answer that |
| `422 paths_changed` | The settings of the machine changed since the job was made: look at the new paths and start again |
| `422 no_work` | Every tool or hole was left out |
| A G-code job on a `grbl` machine fails at once | The server was built without `--features serial` |
| `status` of `/api/v1/health` is `degraded` | The disk takes no file, or a thread failed: read the log and restart |

Every code of the server is listed in `docs/error-codes.json` of EH3D-SERVER, and the families of codes of the suite in [ERROR_CODES.md](../ERROR_CODES.md).

## Nodes

| What you see | Cause and what to do |
|---|---|
| The node refuses control | No token set, or a wrong one |
| Panel answers `409 machine_armed` | A program holds the machine: it does not save settings until it lets go |
| You lost the password | Hold BOOT for eight seconds within the first thirty after power-up: settings and users are erased (EH3D-NODE-BUNGARD) |
| The node opens `EH3D-SETUP-...` again | It got no address for a while: set the network again |

These come from the documentation of the firmware, which has not run on a board.

## A download that does not verify

Do not run it. Download it again from the release page of the repository and check the key you used ([INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY.md)).

## Reporting a problem

Open an issue in the repository of the program with the version, the command, the output and a small invented file that shows it. Do not paste real boards, tokens or passwords. Report a vulnerability privately (`SECURITY.md` of the repository).
