> **DSH port note (2026-12-13):** this pack is dormant reference material in `docs/pstack/automations-benny/`. DSH has no Cursor Automations in this port, so neither automation can run as-is. The operational files below are preserved for their triage/repro contracts; every Cursor-specific step is marked degraded (see `docs/pstack/dsh-adapter.md`). Do not install this pack into a DSH root.

# benny

benny gives you two cursor automations for slack issue reports. one triages each report. the other reproduces confirmed bugs and may prepare a small draft fix.

the files in this directory are dormant setup and automation sources. they do not appear as slash skills.

## set it up

1. point cursor at [`FOR_AGENTS.md`](./FOR_AGENTS.md) and name the target repository.
2. let setup merge this whole directory into the target at `docs/pstack/automations-benny/`. it must preserve destination-only files and review conflicts instead of overwriting local edits.
3. let setup enable pstack in the target repository's `.cursor/settings.json` for shared dependencies:

```json
{
	"plugins": {
		"pstack": { "enabled": true }
	}
}
```

4. keep user-owned configuration outside the copied pack, for example in `docs/pstack/automations-benny/` (user-owned config lives outside the pack). adapt [`configuration.example.yaml`](./templates/configuration.example.yaml) and [`feature-map.example.md`](./skills/reproduce-and-fix-issues/references/feature-map.example.md).
5. commit `.cursor/settings.json`, `docs/pstack/automations-benny/`, and any secret-free configuration before enabling either automation.
6. review each new automation draft or update existing automations in their editors. then send a harmless test report and verify every source-channel post stays in the original thread.
