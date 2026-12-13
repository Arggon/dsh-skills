import argparse
import base64
import csv
import io
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote


ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
STATUS_PATH = DOCS / "anomalyco-status.tsv"
MD_PATH = DOCS / "anomalyco-catalog.md"
TSV_PATH = DOCS / "anomalyco-catalog.tsv"
JSON_PATH = DOCS / "anomalyco-catalog.json"

EXCLUDED = {"opencode", "opencode-rune"}

PROBES = {
    "baku": "ba",
    "browse": "browse",
    "deadbolt": "deadbolt",
    "hex": "hex",
    "opencode": "opencode",
    "opencode-console-cli": "opencode-console",
    "opencode-rune": "opencode-rune",
    "opentunnel": "opentunnel",
    "phonecall": "phonecall",
    "rift": "rift",
    "spaceman": "spaceman",
    "sst": "sst",
    "strobe": "strobe",
    "tear": "tear",
    "terminal-control": "termctrl",
    "thermite": "thermite",
    "torpedo": "torpedo",
}

CURATED = {
    "agents-benchmark": ("E", "other", "", "none", "archived; no licence in API"),
    "anomaly-rune-ui": ("E", "library", "unknown", "cargo", "alpha shared UI showcase; no licence in API"),
    "astro-sst": ("E", "other", "unknown", "", "starter-like repo; no description or licence in API"),
    "baku": ("B", "CLI", "Linux/macOS/Windows", "curl-script", "upstream skill found; agent-first headless Blender CLI+MCP"),
    "bank": ("E", "web-service", "unknown", "none", "tiny Slack currency app; no licence in API"),
    "bellhop": ("D", "web-service", "", "none", "hosted realtime support product; no licence in API, catalog-only"),
    "blackout": ("E", "demo", "", "none", "browser game demo; no licence in API"),
    "blood": ("E", "other", "unknown", "none", "placeholder-sized repo in API (size 2 KiB); no smokeable tool evident"),
    "browse": ("C", "MCP server", "Linux/macOS/Windows", "curl-script/npm/bun", "agent browser MCP useful on Linux; no upstream SKILL.md found"),
    "browser-control": ("E", "MCP server", "unknown", "manual", "archived local browser driver"),
    "bun-ffi-structs": ("D", "library", "unknown", "npm", "FFI struct library; no agent skill surface evident"),
    "bun-yoga": ("D", "library", "unknown", "npm", "layout library binding; catalog-only"),
    "cef-builds": ("E", "other", "unknown", "none", "fork building CEF with proprietary codecs; NOASSERTION licence"),
    "clip": ("E", "desktop-app", "macOS", "none", "macOS-only screen recorder per API description"),
    "crypt": ("D", "desktop-app", "unknown", "", "local-first mail client; no licence in API, catalog-only pending platform evidence"),
    "deadbolt": ("B", "CLI", "Linux/macOS", "curl-script/npm/bun", "upstream skill found; local-first password manager alpha"),
    "demo-ai-app": ("E", "demo", "", "none", "sample demo app"),
    "demo-notes-app": ("E", "demo", "", "none", "sample demo notes app from the SST guide"),
    "effect-http-recorder": ("E", "library", "unknown", "npm", "archived HTTP record/replay library"),
    "extension": ("E", "other", "unknown", "none", "archived; empty-looking repo in API (size 11 KiB)"),
    "fiend": ("E", "other", "unknown", "", "no description or licence in API; purpose not identifiable from API"),
    "flicks": ("D", "desktop-app", "unknown", "", "media server/app; no licence in API, catalog-only"),
    "freenextjsforjim.biz": ("E", "site", "", "none", "joke website source"),
    "furiten": ("D", "other", "unknown", "", "flashcard app; no licence in API, catalog-only"),
    "ghostty-web": ("E", "other", "", "none", "fork; web port without independent value evident"),
    "graft": ("D", "desktop-app", "unknown", "cargo", "GitHub Desktop rebuild desktop app; GUI app, catalog-only"),
    "grim": ("E", "other", "unknown", "", "no description or licence in API; purpose not identifiable from API"),
    "guide": ("E", "site", "Linux/macOS/Windows", "none", "SST guide website/docs source"),
    "harbor": ("E", "other", "unknown", "", "fork; agent-evaluation framework fork without independent value evident"),
    "haunt-archive": ("E", "other", "unknown", "none", "archived; no description or licence in API"),
    "hex": ("B", "desktop-app", "Linux/macOS/Windows", "pacman", "upstream skills found; local voice dictation on Linux"),
    "hokum": ("D", "desktop-app", "Linux", "cargo", "Wayland notification desktop app; catalog-only"),
    "homebrew-tap": ("E", "other", "unknown", "none", "Homebrew tap metadata only"),
    "ideal-stack-preview": ("E", "other", "unknown", "none", "archived; no licence in API"),
    "identity": ("E", "other", "unknown", "none", "archived brand/logo guidelines"),
    "ion": ("E", "library", "unknown", "npm", "archived; API description says moved to sst/sst"),
    "isocast": ("E", "desktop-app", "macOS", "cargo", "macOS/Apple-silicon-only per API description and topics, despite MCP surface"),
    "isserverlessready": ("E", "site", "Linux/macOS/Windows", "none", "website source"),
    "jobmail": ("D", "web-service", "unknown", "", "email-to-git filing service; no licence in API, catalog-only"),
    "justice": ("D", "library", "unknown", "npm", "paragraph justification library and playground; catalog-only"),
    "knobs": ("D", "library", "unknown", "npm", "React/Solid tuning-panel library; no licence in API, catalog-only"),
    "kysely-data-api": ("D", "library", "unknown", "npm", "data-API library; no description in API, catalog-only"),
    "lerna-yarn-starter": ("E", "other", "unknown", "none", "archived starter template"),
    "models.dev": ("B", "dataset", "Linux/macOS/Windows", "none", "upstream skill found; AI model database/API useful to agents"),
    "monorepo-template": ("E", "other", "unknown", "none", "archived monorepo template"),
    "net-tools": ("E", "other", "unknown", "", "fork; networking utilities fork"),
    "nightmail": ("D", "web-service", "", "none", "hosted email product; catalog-only"),
    "niri": ("E", "desktop-app", "Linux", "", "fork; Wayland compositor fork"),
    "oc-plugin-rainbow": ("E", "other", "unknown", "npm", "archived OpenCode TUI theme plugin; no licence in API"),
    "openauth": ("D", "library", "unknown", "npm", "auth framework/library; catalog-only without a specific agent skill"),
    "opencode": ("A", "CLI", "", "", "excluded Tier A"),
    "opencode-ai-sdk-provider": ("D", "library", "unknown", "npm", "AI SDK provider library; catalog-only"),
    "opencode-android": ("E", "desktop-app", "unknown", "none", "archived; Android app, not this Linux desktop"),
    "opencode-bench": ("E", "other", "unknown", "npm", "archived benchmark; no licence in API"),
    "opencode-beta": ("E", "other", "unknown", "none", "placeholder-sized repo in API (size 7 KiB); no tool evident"),
    "opencode-console-cli": ("C", "CLI", "Linux/macOS/Windows", "curl-script/npm", "closest real tool to the nonexistent anomalyco/opencode-cli; connects agents to OpenCode Console; no upstream SKILL.md found"),
    "opencode-drive": ("B", "library", "unknown", "bun", "upstream skill found; drives isolated OpenCode instances"),
    "opencode-github-copilot": ("E", "other", "unknown", "none", "archived; placeholder-sized repo in API (size 1 KiB)"),
    "opencode-mobile": ("E", "other", "unknown", "none", "iOS/Android mobile app, not this Linux desktop"),
    "opencode-plugin-lane": ("C", "other", "unknown", "manual", "Lane worktree-strategy plugin for OpenCode; no upstream SKILL.md found"),
    "opencode-pty": ("E", "CLI", "unknown", "cargo", "README states no longer maintained and moved into anomalyco/opencode"),
    "opencode-rune": ("A", "desktop-app", "", "", "excluded Tier A"),
    "opencode-sdk-go": ("E", "library", "unknown", "manual", "archived generated Go SDK library"),
    "opencode-voice": ("E", "other", "unknown", "none", "archived; placeholder-sized TTS plugin repo in API (size 8 KiB)"),
    "opencode-zed-extension": ("E", "other", "unknown", "none", "archived editor extension repo"),
    "openmono": ("E", "font", "", "manual", "monospace font family (OFL-1.1), not a tool or skill target"),
    "opentui": ("B", "library", "unknown", "npm", "upstream skill found; terminal UI library"),
    "opentui-index": ("E", "site", "", "none", "package index metadata for opentui.com, not a tool"),
    "opentunnel": ("D", "other", "unknown", "", "no description in API; catalog-only pending README evidence"),
    "phonecall": ("C", "MCP server", "unknown", "manual", "agent phone-call CLI+MCP; no upstream SKILL.md found; no licence in API"),
    "provider": ("E", "other", "unknown", "none", "archived; no description or licence in API"),
    "psychoscript": ("D", "library", "Linux/macOS/Windows", "npm/bun", "confined JavaScript runtime library; catalog-only"),
    "pulumi-namecheap": ("E", "library", "unknown", "manual", "archived Pulumi provider"),
    "pulumi-planetscale": ("E", "library", "unknown", "manual", "archived Pulumi provider"),
    "pulumi-railway": ("E", "library", "unknown", "manual", "fork; Pulumi provider fork"),
    "pulumi-sst": ("E", "library", "unknown", "manual", "archived fork; Pulumi provider boilerplate"),
    "pulumi-supabase": ("E", "library", "unknown", "manual", "archived Pulumi provider"),
    "radiant": ("C", "MCP server", "unknown", "manual", "agent-native financial data hub with MCP; no upstream SKILL.md found; no licence in API"),
    "rift": ("D", "other", "unknown", "", "no description in API; catalog-only pending README evidence"),
    "rune": ("D", "library", "unknown", "cargo", "native UI framework library; catalog-only"),
    "scoop-bucket": ("E", "other", "Windows", "none", "archived Scoop bucket manifests"),
    "serverless-stack-resources-sample": ("E", "demo", "unknown", "none", "archived sample app"),
    "slack-support": ("E", "web-service", "unknown", "none", "archived Slack support bot"),
    "social-cards": ("E", "web-service", "", "npm", "guide sample app generating social cards"),
    "spaceman": ("E", "desktop-app", "macOS", "manual", "upstream skill exists but macOS-only tiling window manager"),
    "sqr": ("E", "other", "unknown", "none", "archived Spotify report app; no licence in API"),
    "sst": ("B", "CLI", "Linux/macOS/Windows", "npm/curl-script", "upstream skill found; full-stack deployment CLI/framework"),
    "sst-start-demo": ("E", "demo", "unknown", "none", "archived demo app"),
    "sst-weekly-repos": ("E", "other", "unknown", "none", "archived"),
    "strobe": ("B", "CLI", "Linux/macOS/Windows", "bun", "upstream skill found; agent-native performance measurement CLI+MCP"),
    "tear": ("B", "CLI", "Linux/macOS/Windows", "npm/bun", "upstream skill found; deterministic model and property testing toolkit"),
    "telemetry": ("E", "web-service", "", "none", "SST telemetry storage app; no licence in API"),
    "terminal-control": ("B", "CLI", "unknown", "cargo", "upstream skill found; terminal control/inspection CLI+MCP for agents"),
    "textjs": ("D", "library", "unknown", "npm", "React browser-console framework library; catalog-only"),
    "thermite": ("C", "other", "unknown", "", "description says infrastructure as code for agents; no upstream SKILL.md found; no licence in API, needs smokeability check"),
    "torpedo": ("C", "other", "unknown", "manual", "private-network database connectivity tool; no upstream SKILL.md found; tiny repo needs smokeability check"),
    "totem": ("D", "other", "unknown", "cargo", "research home-automation platform; catalog-only"),
    "transcribe.cpp": ("E", "library", "unknown", "manual", "fork; ggml speech-to-text library fork"),
    "tree-sitter-clojure": ("E", "library", "unknown", "manual", "fork; tree-sitter grammar fork"),
    "tree-sitter-vue": ("E", "library", "unknown", "manual", "fork; tree-sitter grammar fork"),
    "tutorial-links-app": ("E", "demo", "unknown", "none", "archived tutorial app"),
    "v1-conf": ("E", "site", "Linux/macOS/Windows", "none", "conference website source"),
    "v2": ("E", "library", "unknown", "npm", "legacy SST v2 line superseded by sst"),
    "zed-extensions": ("E", "other", "unknown", "none", "fork; extensions registry fork"),
}

FIELDNAMES = [
    "name",
    "description",
    "language",
    "stars",
    "pushed_at",
    "archived",
    "fork",
    "licence",
    "homepage",
    "topics",
    "size_kib",
    "type",
    "platforms",
    "install",
    "upstream_skill_md",
    "already_installed_here",
    "tier",
    "tier_reason",
    "skill_status",
    "smoke_status",
    "status_notes",
]

MD_HEADERS = [
    "Repo",
    "Description",
    "Language",
    "Stars",
    "Pushed at",
    "Archived",
    "Fork",
    "Licence (SPDX)",
    "Homepage",
    "Topics",
    "Size (KiB)",
    "Type (inferred)",
    "Platforms (inferred)",
    "Install (inferred)",
    "Upstream SKILL.md",
    "Installed here",
    "Tier",
    "Tier reason",
    "Skill status",
    "Smoke status",
    "Status notes",
]

TIER_DEFINITIONS = [
    ("A", "excluded: anomalyco/opencode and anomalyco/opencode-rune only"),
    ("B", "useful and an upstream skill exists: port it"),
    ("C", "useful on Linux or for agents, no upstream skill: write a new skill"),
    ("D", "library/framework: skill only if clearly useful and smokeable, otherwise catalog-only"),
    ("E", "discard: archived, demo, site, branding, fork without independent value, macOS-only, experiment, or no-licence alpha toy"),
]


def clean(value):
    text = "" if value is None else str(value)
    text = text.replace("|", "/")
    text = re.sub(r"[\t\r\n]+", " ", text)
    text = re.sub(r" +", " ", text)
    return text.strip()


def decode_pages(text):
    values = []
    decoder = json.JSONDecoder()
    index = 0
    length = len(text)
    while True:
        while index < length and text[index].isspace():
            index += 1
        if index >= length:
            return values
        value, index = decoder.raw_decode(text, index)
        values.append(value)


def run_gh(args, timeout=120):
    return subprocess.run(["gh"] + args, capture_output=True, text=True, timeout=timeout)


def fetch_repos():
    result = run_gh(["api", "orgs/anomalyco/repos", "--paginate"])
    if result.returncode != 0:
        raise RuntimeError("gh api orgs/anomalyco/repos failed: " + result.stderr.strip())
    repos = []
    for page in decode_pages(result.stdout):
        if isinstance(page, list):
            repos.extend(page)
        elif isinstance(page, dict) and isinstance(page.get("items"), list):
            repos.extend(page["items"])
    return repos


def fetch_skill_paths():
    query = quote("org:anomalyco filename:SKILL.md", safe="")
    result = run_gh(["api", "search/code?q=" + query + "&per_page=100", "--paginate"])
    if result.returncode != 0:
        print("warning: code search failed, upstream SKILL.md paths unavailable: " + result.stderr.strip(), file=sys.stderr)
        return {}
    paths = {}
    for page in decode_pages(result.stdout):
        items = page.get("items", []) if isinstance(page, dict) else []
        for item in items:
            repo = item.get("repository") or {}
            name = repo.get("name")
            path = item.get("path")
            if name and path:
                paths.setdefault(name, [])
                if path not in paths[name]:
                    paths[name].append(path)
    for name in paths:
        paths[name] = sorted(paths[name])
    return paths


def fetch_readme_head(name):
    result = run_gh(["api", "repos/anomalyco/" + name + "/readme", "-H", "Accept: application/vnd.github.raw+json"], timeout=60)
    if result.returncode == 0:
        return result.stdout[:6000]
    result = run_gh(["api", "repos/anomalyco/" + name + "/readme"], timeout=60)
    if result.returncode != 0:
        return ""
    try:
        payload = json.loads(result.stdout)
        content = payload.get("content", "")
        return base64.b64decode(content).decode("utf-8", "replace")[:6000]
    except Exception:
        return ""


def load_status():
    status = {}
    if not STATUS_PATH.exists():
        return status
    text = STATUS_PATH.read_text(encoding="utf-8")
    reader = csv.DictReader(io.StringIO(text), delimiter="\t")
    if reader.fieldnames is None:
        return status
    for row in reader:
        if row is None:
            continue
        name = clean(row.get("name"))
        if not name:
            continue
        notes = row.get("notes") or ""
        extra = row.get(None)
        if extra:
            notes = notes + " " + " ".join(extra)
        status[name] = {
            "skill_status": clean(row.get("skill_status")),
            "smoke_status": clean(row.get("smoke_status")),
            "status_notes": clean(notes),
        }
    return status


def has_any(text, needles):
    return any(needle in text for needle in needles)


def mac_only(text):
    if "linux" in text:
        return False
    return bool(re.search(r"\bmacos\b|\bdarwin\b|\bmac-only\b|for mac\b|mac only", text))


def heuristic_tier(repo, text, skill_paths):
    if repo.get("archived"):
        return "E", "archived in API"
    if repo.get("fork"):
        return "E", "fork in API without independent value evident (inferred)"
    if mac_only(text):
        return "E", "macOS-only indicated by description/topics/README head (inferred)"
    if has_any(text, ["demo", "sample app", "starter template", "tutorial app", "boilerplate", "website source", "conference website", "font family", "brand guideline", "logo and brand"]):
        return "E", "demo/site/font/branding indicated by name/description/topics (inferred)"
    if skill_paths:
        return "B", "upstream SKILL.md found by code search (inferred usefulness)"
    if has_any(text, ["library", "framework", "sdk", "bindings", "grammar", "engine"]):
        return "D", "library/framework indicated by name/description/topics (inferred)"
    if has_any(text, ["mcp", "cli", "command-line", "command line", "agent"]):
        return "C", "CLI/MCP/agent tool indicated by name/description/topics (inferred)"
    if not repo.get("description") and not repo.get("license"):
        return "E", "no description or licence in API and no tool surface evident (inferred)"
    return "D", "catalog-only by heuristic (inferred)"


def heuristic_type(repo, name, text):
    if has_any(name, ["demo"]):
        return "demo"
    if "font" in text or "typeface" in text:
        return "font"
    if has_any(text, ["database of", "dataset", "catalog of models"]):
        return "dataset"
    if has_any(text, ["website source", "guide website", "conference website", "docs source", "source for"]) and (repo.get("homepage") or "site" in text):
        return "site"
    if "mcp server" in text or ("mcp" in text and "server" in text):
        return "MCP server"
    if has_any(text, ["desktop app", "window manager", "notifications for", "media server"]):
        return "desktop-app"
    if has_any(text, ["library", "framework", "sdk", "bindings", "grammar"]):
        return "library"
    if has_any(text, ["command-line", "command line", " cli", "cli "]) or text.strip().endswith("cli"):
        return "CLI"
    if repo.get("homepage") and has_any(text, ["app", "service", "platform", "server"]):
        return "web-service"
    return "other"


def heuristic_platforms(text, rtype, homepage):
    if "cross-platform" in text or "cross platform" in text:
        return "Linux/macOS/Windows"
    platforms = []
    if "linux" in text or "wayland" in text:
        platforms.append("Linux")
    if re.search(r"\bmacos\b|\bdarwin\b|\bmac\b", text):
        platforms.append("macOS")
    if "windows" in text or "win32" in text or "powershell" in text:
        platforms.append("Windows")
    if platforms:
        return "/".join(platforms)
    if homepage and rtype in {"site", "web-service", "dataset", "demo"}:
        return "Linux/macOS/Windows"
    return "unknown"


def heuristic_install(readme_text, language, rtype):
    text = readme_text.lower()
    patterns = [
        (r"curl[^\n]*\|\s*(sh|bash)\b", "curl-script"),
        (r"irm[^\n]*\|\s*iex\b", "curl-script"),
        (r"\bpacman\b", "pacman"),
        (r"\b(aur|yay|paru)\b", "AUR"),
        (r"cargo\s+install\b", "cargo"),
        (r"\bnpm\s+(install|i\s|add)\b|\bnpx\b", "npm"),
        (r"\bbun\s+(add|install|x)\b|\bbunx\b", "bun"),
        (r"brew\s+install\b", "manual"),
        (r"go\s+(install|get)\b", "manual"),
        (r"\b(pip|uv)\s+(install|add|sync|run)\b", "manual"),
    ]
    best = None
    for priority, pair in enumerate(patterns):
        match = re.search(pair[0], text)
        if match:
            candidate = (match.start(), priority, pair[1])
            if best is None or candidate < best:
                best = candidate
    if best is not None:
        return best[2]
    if rtype in {"site", "font", "dataset", "demo"}:
        return "none"
    if language == "Rust":
        return "cargo"
    if language in {"TypeScript", "JavaScript"}:
        return "npm"
    if language in {"Go", "Python", "Shell"}:
        return "manual"
    return "none"


def build_rows():
    if shutil.which("gh") is None:
        raise RuntimeError("gh CLI not found on PATH")
    repos = fetch_repos()
    skill_map = fetch_skill_paths()
    status_map = load_status()
    repos = sorted(repos, key=lambda item: (str(item.get("name", "")).lower(), str(item.get("name", ""))))
    names = {str(repo.get("name")) for repo in repos}
    unknown_curated = sorted(set(CURATED) - names)
    if unknown_curated:
        print("warning: curated entries not in API repos: " + ", ".join(unknown_curated), file=sys.stderr)
    unknown_probes = sorted(set(PROBES) - names)
    if unknown_probes:
        print("warning: probe entries not in API repos: " + ", ".join(unknown_probes), file=sys.stderr)
    json_rows = []
    flat_rows = []
    for repo in repos:
        name = str(repo.get("name", ""))
        curated = CURATED.get(name)
        curated_tier = curated[0] if curated else ""
        curated_type = curated[1] if curated else ""
        curated_platforms = curated[2] if curated else ""
        curated_install = curated[3] if curated else ""
        curated_reason = curated[4] if curated else ""
        needs_readme = name not in EXCLUDED and (curated is None or curated_install == "")
        readme_head = fetch_readme_head(name) if needs_readme else ""
        description = clean(repo.get("description"))
        topics = [clean(topic) for topic in (repo.get("topics") or []) if clean(topic)]
        language = clean(repo.get("language"))
        text = " ".join([name, description, " ".join(topics), " ".join(topics), readme_head]).lower()
        skill_paths = skill_map.get(name, [])
        if curated_tier:
            tier = curated_tier
            tier_reason = curated_reason
        else:
            tier, tier_reason = heuristic_tier(repo, text, skill_paths)
        rtype = curated_type or heuristic_type(repo, name.lower(), text)
        platforms = curated_platforms or heuristic_platforms(text, rtype, clean(repo.get("homepage")))
        install = curated_install or heuristic_install(readme_head, language, rtype)
        licence_obj = repo.get("license")
        if not licence_obj:
            licence = "none"
        else:
            licence = clean(licence_obj.get("spdx_id") or "NOASSERTION") or "NOASSERTION"
        probe = PROBES.get(name)
        if probe is None:
            installed = "unknown"
        else:
            found = shutil.which(probe)
            installed = "yes (" + found + ")" if found else "no"
        overlay = status_map.get(name, {"skill_status": "", "smoke_status": "", "status_notes": ""})
        json_row = {
            "name": name,
            "description": description,
            "language": language or None,
            "stars": int(repo.get("stargazers_count") or 0),
            "pushed_at": clean(repo.get("pushed_at")),
            "archived": bool(repo.get("archived")),
            "fork": bool(repo.get("fork")),
            "licence": licence,
            "homepage": clean(repo.get("homepage")),
            "topics": topics,
            "size_kib": int(repo.get("size") or 0),
            "type": clean(rtype),
            "platforms": clean(platforms),
            "install": clean(install),
            "upstream_skill_md": list(skill_paths),
            "already_installed_here": installed,
            "tier": tier,
            "tier_reason": clean(tier_reason),
            "skill_status": overlay["skill_status"],
            "smoke_status": overlay["smoke_status"],
            "status_notes": overlay["status_notes"],
            "inferred_fields": "type,platforms,install,tier,tier_reason",
        }
        json_rows.append(json_row)
        flat = {}
        for field in FIELDNAMES:
            value = json_row.get(field)
            if isinstance(value, bool):
                flat[field] = "true" if value else "false"
            elif isinstance(value, list):
                separator = ";" if field == "upstream_skill_md" else ","
                flat[field] = separator.join(value) if field == "upstream_skill_md" else ",".join(value)
                if field == "upstream_skill_md" and value:
                    flat[field] = "; ".join(value)
            elif value is None:
                flat[field] = ""
            else:
                flat[field] = clean(value)
        flat_rows.append(flat)
    return json_rows, flat_rows


def render_markdown(flat_rows):
    counts = Counter(row["tier"] for row in flat_rows)
    lines = []
    lines.append("# anomalyco catalog")
    lines.append("")
    lines.append("Catalog of every public `anomalyco` repository returned by `gh api orgs/anomalyco/repos --paginate`, sorted by repository name. One row per repository.")
    lines.append("")
    lines.append("## How to regenerate")
    lines.append("")
    lines.append("```sh")
    lines.append("python3 scripts/inventory-anomalyco.py")
    lines.append("python3 scripts/inventory-anomalyco.py --check")
    lines.append("```")
    lines.append("")
    lines.append("Outputs: `docs/anomalyco-catalog.md`, `docs/anomalyco-catalog.tsv`, and `docs/anomalyco-catalog.json`. The script uses only the Python standard library and the `gh` CLI. `--check` regenerates in memory and exits 1 if the committed files differ.")
    lines.append("")
    lines.append("The optional overlay `docs/anomalyco-status.tsv` (columns: `name`, `skill_status`, `smoke_status`, `notes`) is merged by repository name when present. The generator works when it is absent or header-only; the merged columns are then empty.")
    lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append("- `anomalyco/opencode-cli` does NOT exist as a public repository: it is not returned by the org repository list, and `gh repo view anomalyco/opencode-cli` fails with repository not found. The closest real tool in this catalog is `opencode-console-cli`.")
    lines.append("- Tier A (`opencode`, `opencode-rune`) is excluded from later porting work; every other public repository is in scope for tiering, for a total of " + str(len(flat_rows)) + " rows.")
    lines.append("- API fields (name, description, language, stars, pushed_at, archived, fork, licence, homepage, topics, size) are taken verbatim from the GitHub API, except that a null licence object is rendered as `none` and `NOASSERTION` is preserved. Size is the API `size` field in KiB.")
    lines.append("- Inferred fields: `type`, `platforms`, `install`, `tier`, and `tier_reason` are inferred from the curated override data in `scripts/inventory-anomalyco.py` plus documented heuristics over name, description, topics, language, and README heads. They are judgments, not API facts.")
    lines.append("- `install` value `curl-script` means upstream suggests a curl/install script; this project does NOT use curl-pipe-shell installs. Multiple evidenced channels are comma-separated.")
    lines.append("- `already_installed_here` is probed at generation time with `shutil.which` for curated binary names only; `unknown` means no obvious binary name is curated for that repository. Results are machine-specific.")
    lines.append("- `upstream_skill_md` lists paths returned by GitHub code search for `org:anomalyco filename:SKILL.md` (semicolon-separated in markdown/TSV, a list in JSON).")
    lines.append("- No timestamp is emitted, so rerunning on the same API snapshot produces no diff.")
    lines.append("")
    lines.append("## Tier definitions")
    lines.append("")
    for tier, definition in TIER_DEFINITIONS:
        lines.append("- **" + tier + "** — " + definition + ".")
    lines.append("")
    lines.append("## Counts per tier")
    lines.append("")
    lines.append("| Tier | Count |")
    lines.append("|---|---|")
    for tier, _definition in TIER_DEFINITIONS:
        lines.append("| " + tier + " | " + str(counts.get(tier, 0)) + " |")
    lines.append("| Total | " + str(len(flat_rows)) + " |")
    lines.append("")
    lines.append("## Known upstream skills (Tier B)")
    lines.append("")
    tier_b = [row for row in flat_rows if row["tier"] == "B"]
    if tier_b:
        for row in tier_b:
            paths = row["upstream_skill_md"] or "(no path returned by code search)"
            lines.append("- `" + row["name"] + "`: " + paths + " — " + row["tier_reason"] + ".")
    else:
        lines.append("- None.")
    lines.append("")
    lines.append("Code-search hits outside Tier B (for transparency):")
    lines.append("")
    others = [row for row in flat_rows if row["tier"] != "B" and row["upstream_skill_md"]]
    if others:
        for row in others:
            lines.append("- `" + row["name"] + "` (Tier " + row["tier"] + "): " + row["upstream_skill_md"] + " — " + row["tier_reason"] + ".")
    else:
        lines.append("- None.")
    lines.append("")
    lines.append("## Catalog")
    lines.append("")
    lines.append("| " + " | ".join(MD_HEADERS) + " |")
    lines.append("|" + "|".join(["---"] * len(MD_HEADERS)) + "|")
    for row in flat_rows:
        cells = [row[field] for field in FIELDNAMES]
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")
    return "\n".join(lines)


def render_tsv(flat_rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=FIELDNAMES, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    writer.writeheader()
    for row in flat_rows:
        writer.writerow(row)
    return output.getvalue()


def render_json(json_rows):
    return json.dumps(json_rows, indent=2, ensure_ascii=False) + "\n"


def generate():
    json_rows, flat_rows = build_rows()
    return render_markdown(flat_rows), render_tsv(flat_rows), render_json(json_rows), flat_rows


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        md_text, tsv_text, json_text, flat_rows = generate()
    except RuntimeError as error:
        print("error: " + str(error), file=sys.stderr)
        return 2
    targets = [(MD_PATH, md_text), (TSV_PATH, tsv_text), (JSON_PATH, json_text)]
    if args.check:
        differs = []
        for path, content in targets:
            current = path.read_text(encoding="utf-8") if path.exists() else None
            if current != content:
                differs.append(str(path))
        if differs:
            print("catalog differs: " + ", ".join(differs))
            return 1
        print("OK: catalog in sync (" + str(len(flat_rows)) + " repos)")
        return 0
    DOCS.mkdir(parents=True, exist_ok=True)
    for path, content in targets:
        path.write_text(content, encoding="utf-8", newline="\n")
    counts = Counter(row["tier"] for row in flat_rows)
    summary = ", ".join(tier + "=" + str(counts.get(tier, 0)) for tier, _definition in TIER_DEFINITIONS)
    print("wrote " + str(MD_PATH) + ", " + str(TSV_PATH) + ", " + str(JSON_PATH) + " (" + str(len(flat_rows)) + " repos; " + summary + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())