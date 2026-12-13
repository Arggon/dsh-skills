---
name: opentunnel
description: "Use when asked for a quick public URL for a local development service, to check opentunnel tunnel/route/service status read-only, or to explain opentunnel blind-TLS claims with their warnings. Explicit caveat: a live tunnel (`up`, `route add`, `serve`) is unverified-live and was intentionally NOT RUN for this skill — never run it without explicit user confirmation, because it publishes the local service. Not for treating a route URL as authentication, and not for trusting the loopback peer inside an app for tunneled traffic."
---

# opentunnel

opentunnel gives a local development service a quick public URL through the upstream `opentunnel.xyz` relay: one tunnel identity and a set of subdomain routes per profile, with a background service keeping them connected. A target is a local port or `host:port`; a route is the public name that reaches it.

Paths are relative to this skill's directory — the directory containing this SKILL.md — for any path this skill names under its own directory. Paths to the user's projects and local services resolve relative to that project (the working directory), not to this skill. This skill bundles no scripts or sibling reference files of its own besides [NOTICE.md](NOTICE.md); upstream behaviour beyond `--help` is labelled claimed-upstream, not verified here. Smoke checks live at [../../evals/opentunnel/smoke-checklist.md](../../evals/opentunnel/smoke-checklist.md).

## When to use this skill

- Use when asked for a quick public URL for a local dev service (a webhook test, a shareable preview, a one-off demo) **and** the user confirms publishing that exact service, or when asked to check tunnel, route, or service status read-only, or to explain the blind-TLS claim and its limits.
- Status checks are read-only and safe to run without a confirmation gate: `status` and `route list` publish nothing.
- Not for authentication: a route URL is never a credential, a session, or an authorisation check (see Safety), and not for apps trusting the loopback peer for tunneled traffic.
- Not as a silent substitute for another tunnel tool. `cloudflared` and `ngrok` were absent on the verification host (`command -v cloudflared` and `command -v ngrok` each exit 1 in the 2026-12-13 recheck, consistent with the earlier R1 measurement), so opentunnel is the tool present here — choose it only with confirmation, never by assumption.

## Safety — read before any publishing command

- **Get explicit user confirmation before any `up` or `route add`** (and before `serve`, which is the same exposure in the foreground). Both publish a local service to a public URL: per `--help`, `up` creates the tunnel if needed and runs the service, starting it at login where systemd or launchd is available, and `route add` brings the tunnel up. Confirmation must name the exact target (port or `host:port`), profile, and route name. Never run them speculatively, and never in a verification/smoke pass.
- **Blind TLS is claimed-upstream, not verified here.** The upstream claim is that the server sees only SNI/ClientHello metadata, never the key or plaintext, and the local client terminates TLS. This skill's verification ran no live tunnel, so treat blind TLS as a vendor claim to repeat with that label — never as measured fact.
- **URL knowledge is access, not authentication.** Anyone who learns the route URL can reach the service. Without `--name`, `--help` says the generated route name is random 16 characters so its URL can't be guessed, but unguessable is not authentication: a leaked, logged, or guessed readable name (a `--name` you chose, or `@` for the tunnel hostname itself) is full access. The app itself must authenticate and authorise every request; opentunnel adds no identity check.
- **Loopback-trust warning for apps:** an app must not trust the loopback peer for tunneled traffic. A request arriving via the tunnel reaches the local service over loopback, so "it came from localhost" proves nothing about the visitor. Use `--proxy-protocol v1|v2` only when the target is configured to expect a PROXY header and is listening on loopback; otherwise leave it off — per `--help`, a target that does not expect the header rejects or misreads those connections.
- **Teardown is unverified-live too.** `down`, `route remove`, and `delete` below are documented from `--help` only and were not run here. `down` disconnects (stops the service and stops it starting at login), `route remove <NAME>` removes one route, and `delete --yes` deletes the tunnel for good, losing its hostname — destructive, so confirm before running it. After any teardown that a confirmed session actually runs, verify with `status` (expect the service line to report stopped and the route gone) and `pgrep -x opentunnel` (expect exit 1, no process).
- **No live tunnel was run for this skill, by design.** Public exposure is the risk being gated; `status`/`route list` evidence below proves only the read-only surface.

## Prerequisites — verified cheaply, live unverified

Verified on this machine, 2026-12-13 (ship recheck; read-only commands only):

- `opentunnel --version` -> `opentunnel 0.7.0`, exit 0. `command -v opentunnel` exit 0 (installed under the user-space npm prefix recorded in Install).
- `opentunnel --help` and every subcommand help (`up`, `down`, `status`, `route`, `route add`, `route remove`, `serve`, `delete`) exit 0. Verbs are `up`/`down`/`status`/`route` (`add`/`remove`/`list`)/`serve`/`delete`, plus global `--profile` (default `default`, env `OPENTUNNEL_PROFILE`) and `--ca-cert` (PEM of extra CAs for TLS-inspecting proxies; the OS trust store is already used).
- Isolated-XDG `opentunnel status` -> exit 0: `No tunnel exists for this profile. Create one with: opentunnel up`, `No routes configured.`, `Service: stopped (connect with: opentunnel up)`. Isolated-XDG `opentunnel route list` -> exit 0, `No routes configured.` Those runs created no tunnel, no routes, and no daemon (`pgrep -x opentunnel` exit 1).
- **Live tunnel unverified:** no `up`, `route add`, `serve`, `down`, `route remove`, or `delete` was run. Every live command below is from `--help` only and labelled unverified-live.

## Install (verified channel)

- Documented install is the user-space npm package, which ships the launcher for the prebuilt binary — no administrator rights, no pipe-into-a-shell install is used or needed:

  ```sh
  npm install -g --prefix ~/.local opentunnel
  opentunnel --version
  opentunnel --help
  opentunnel status
  ```

- The version verified by `--version` above is 0.7.0. `status` before anything else is the normal first run: with no tunnel yet it exits 0 reporting no tunnel, no routes, and service stopped.

## Status-first workflow

1. **Run `opentunnel status` first** (add `--profile <name>` only if the user names a profile). Read-only: it shows the tunnel, its routes, and the connection, and it is the state check before and after everything else. `opentunnel route list` is the same read-only view of routes alone.
2. **Name the exact publish, then get confirmation** (Safety): target port or `host:port`, profile (default `default`), and route name — random by default, a chosen lowercase DNS label with `--name`, or `@` for the tunnel hostname itself. Readable names are guessable; say so before using one.
3. **Only after explicit confirmation**, run the publishing command from the table below (from `--help` only, unverified-live). `route add` both adds the route and brings the tunnel up; plain `up` connects the device and creates the tunnel if needed.
4. **Verify and report what actually happened**: re-run `opentunnel status` and `opentunnel route list`, report the printed hostname/URL, route, and service state verbatim. Do not report a public URL, a blind-TLS property, or a login-start registration as observed unless the live output showed it.
5. **Tear down when asked** with the teardown commands below, then run the service-stop check (`status` service line stopped, route gone, `pgrep -x opentunnel` exit 1) and report that evidence.

## Commands (from `--help` only; live = unverified-live)

| Command | From `--help` | Live status |
|---|---|---|
| `opentunnel status` | Show the tunnel, its routes, and the connection | Verified read-only in an isolated XDG home (no tunnel/routes, service stopped) |
| `opentunnel route list` | List routes | Verified read-only isolated: `No routes configured.` |
| `opentunnel route add <TARGET>` | Add a route and bring the tunnel up; target is a port (`3000`) or `host:port` (`127.0.0.1:3000`); without `--name` the name is random 16 characters; adding the same target again keeps that route, different options update it | unverified-live — explicit confirmation required |
| `opentunnel up` | Connect this device: create the tunnel if needed and run the service, starting it at login where systemd or launchd is available | unverified-live — explicit confirmation required |
| `opentunnel serve` | Run the service in the foreground (containers, debugging) | unverified-live — publishes like `up`; explicit confirmation required |
| `opentunnel route remove <NAME>` | Remove a route | unverified-live (teardown) |
| `opentunnel down` | Disconnect: stop the service and stop starting it at login | unverified-live (teardown) |
| `opentunnel delete --yes` | Delete the tunnel for good, losing its hostname; `--yes` confirms deletion | unverified-live (teardown, destructive) |

Route-add options from `--help`: `--name <NAME>` (one lowercase DNS label, or `@` for the tunnel hostname itself), `--proxy-protocol <v1|v2>` (only for a target configured to expect it), plus the global `--profile` and `--ca-cert`. Examples in shape only — run none of them without confirmation:

```sh
opentunnel route add 3000
opentunnel route add 127.0.0.1:3000 --name api
opentunnel up
```

## Teardown and service-stop check (all unverified-live)

- `opentunnel route remove <NAME>` removes one route; `opentunnel down` stops the service and its login start without deleting the tunnel identity; `opentunnel delete --yes` deletes the tunnel for good and loses the hostname. Do not conflate `down` with `delete`.
- After a teardown that was actually run and confirmed: `opentunnel status` should show the route gone and `Service: stopped`, and `pgrep -x opentunnel` should exit 1 (no running service process). Report the actual output, not the expectation.

## Alternatives on this host

`cloudflared` and `ngrok` are absent here (see When to use), so there is no measured fallback tunnel on this machine. If the user prefers one of those, say it is not installed and stop at the confirmation question rather than silently publishing through opentunnel instead.

## Not verified

- Any live tunnel: `up`, `route add`, `route remove`, `serve`, `down`, and `delete` were not run; public-URL reachability, blind-TLS behaviour (claimed-upstream only), service registration/login start, reconnect, and PROXY-protocol handling are all unverified-live. See [NOTICE.md](NOTICE.md) and the smoke checklist linked at the top.