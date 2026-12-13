# NOTICE — opentunnel (port)

| Item | Value |
|---|---|
| This port | `skills/opentunnel/SKILL.md` (this directory) |
| Upstream repository | `anomalyco/opentunnel` — https://github.com/anomalyco/opentunnel |
| Upstream version / channel at port time | npm package `opentunnel` 0.7.0 (launcher for the prebuilt `opentunnel` binary); installed user-space per the wave smoke, binary reached as `opentunnel` on PATH |
| Licence | MIT (SPDX: `MIT`) — the installed npm 0.7.0 `package.json` reports `license: MIT` and repository `git+https://github.com/anomalyco/opentunnel.git`. The npm tarball ships no standalone licence file, so no licence text is reproduced here from an unverified copy |
| Port date | 2026-12-13 |

## Porting decisions

- Authored for this repo from measured CLI evidence (`--version`, `--help` with every subcommand, isolated-XDG `status` and `route list`) plus upstream README claims, each labelled claimed-upstream where it is a claim (notably blind TLS: the server is claimed to see SNI/ClientHello only, never the key or plaintext, with the local client terminating TLS). The upstream README's own install snippet is deliberately not reproduced.
- Install recorded is the measured user-space npm channel only (`npm install -g --prefix ~/.local opentunnel`, wave-smoke exit 0). No pipe-into-a-shell install is used or instructed.
- Safety is the centre of the port: status-first read-only workflow, explicit user confirmation before any `up`, `route add`, or `serve` (each publishes the local service), URL-knowledge-is-access-not-authentication, the loopback-trust warning for apps, and teardown (`down`/`route remove`/`delete`) labelled unverified-live with a service-stop check.
- Live tunnel intentionally NOT RUN by design (public exposure). Nothing in this port claims a tunnel was created, a public URL answered, or blind TLS held in practice.
- Excluded, deliberately: no binary, package, upstream source, or fixture is bundled; no sibling scripts or reference files exist in this port beyond `SKILL.md` and this `NOTICE.md`. No host home-path literals were introduced; paths in the skill are relative to the skill directory or the user's project.

## Verification (2026-12-13, ship recheck)

Evidence: wave-smoke section in the port brief (npm install and first isolated status), re-run cheaply at ship time as follows. The earlier detail note under the temp deepdive directory was absent at recheck, so all ship evidence below was re-run directly. Machine: linux/x86_64.

- Wave smoke (prior, per brief): `npm install -g --prefix ~/.local opentunnel` exit 0; binary on PATH; `opentunnel --version` exit 0 = 0.7.0. Not re-run at ship time (install is unchanged); the version/help/status commands below were re-run.
- `opentunnel --version` -> exit 0, `opentunnel 0.7.0`.
- `opentunnel --help` -> exit 0: `Create and manage blind TLS tunnels`; verbs `up`/`down`/`status`/`route`/`serve`/`delete`/`help`; global `--profile` (default `default`, env `OPENTUNNEL_PROFILE`) and `--ca-cert` (extra CA PEM for TLS-inspecting proxies, OS trust store already used).
- Subcommand help, each exit 0: `route --help` (`add`/`remove`/`list`; `add` brings the tunnel up, target is a port or `host:port`, without `--name` a random 16-character name, repeat-target keeps the route, changed options update it), `route add --help` (`--name` one lowercase DNS label or `@`; `--proxy-protocol v1|v2` only for a target expecting it), `route remove --help`, `up --help` (create tunnel if needed, start at login where systemd/launchd available), `down --help` (stop service and stop starting at login), `serve --help` (foreground, containers/debugging), `delete --help` (`--yes` confirms, losing its hostname), `status --help`.
- Isolated-XDG `opentunnel status` -> exit 0: `Profile: default`, `No tunnel exists for this profile. Create one with: opentunnel up`, `No routes configured.`, `Service: stopped (connect with: opentunnel up)`. Isolated-XDG `opentunnel route list` -> exit 0, `No routes configured.` The throwaway XDG directory was removed afterwards and was absent on re-check.
- `pgrep -x opentunnel` -> exit 1 (no running opentunnel process; no daemon or service was started by these read-only runs).
- Installed package metadata (read locally, values only): name `opentunnel`, version `0.7.0`, licence `MIT`, repository `git+https://github.com/anomalyco/opentunnel.git`. The installed package directory contains no standalone licence file.
- Alternatives: `command -v cloudflared` exit 1 (not found); `command -v ngrok` exit 1 (not found) — consistent with the earlier R1 measurement that both are absent on this host.

## Not verified — live tunnel intentionally NOT RUN

- `opentunnel up`, `opentunnel route add` (any target/name/`--proxy-protocol` form), `opentunnel serve`: not run. Tunnel creation, public hostname/URL assignment, and visitor reachability are unverified-live.
- Blind-TLS behaviour in practice: claimed-upstream only (server sees SNI/ClientHello only, never key/plaintext; local client terminates) — not verified here, no live traffic was sent.
- Teardown in practice: `opentunnel down`, `opentunnel route remove`, `opentunnel delete --yes` not run; service stop, login-start removal, and hostname loss are help-text only, unverified-live. The service-stop check in the skill is the procedure to run after a confirmed teardown, not evidence it was done.
- Background-service mechanics beyond help text (systemd/launchd registration, reconnect/backoff, certificate renewal): upstream/readme claims only, not exercised.