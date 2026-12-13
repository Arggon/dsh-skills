import json
import re
import sys
from pathlib import Path


ALLOWLIST = [
    "AboutPane", "Channel", "UpdateStatus", "AboutLink", "Button", "ButtonTone", "ButtonSize",
    "Callout", "StatusPalette", "Role", "Accent", "Cvd", "ConfirmButton", "ConfirmState",
    "CopyButton", "DecisionCard", "CandidateOption", "SettleGuard", "EmptyState", "FactRow",
    "SecretRow", "OtpRow", "KeySize", "Material", "Held", "ShellLayout", "ActionMenu",
    "MenuState", "MenuItem", "MenuKey", "ModalPanel", "ModalSheet", "ScrimBounds", "CommandPalette",
    "PaletteState", "PaletteItem", "PaletteStep", "PaletteKey", "PermissionRow", "PermissionStatus",
    "PermissionChecklist", "Picker", "PickerStyle", "PickerState", "PickerOption", "Segmented",
    "SettingsRow", "SettingsCard", "SettingsSection", "SettingsShell", "ShellStyle", "NavItem",
    "SidebarState", "SettingsSearch", "SettingsSearchState", "SettingEntry", "SettingHit",
    "ShortcutRecorder", "RecorderPhase", "Reserved", "StatusPill", "PillColors", "SurfaceLevel",
    "Paint", "DensityProfile", "Metrics", "Radii", "Tone", "ToastHost", "ToastOverlay", "Toast",
    "StepIndicator", "StepState", "DropZone", "Panel", "Card", "Floating", "Overlay",
]
DENYLIST = [
    "buttonmaterial", "segmentedcontrol", "toggleswitch", "uiswitch", "materialswitch",
    "switchcontrol", "fluenttoggle", "materialbutton", "swiftuitoggle",
]
STOPWORDS = {
    "the", "a", "an", "and", "or", "for", "with", "this", "that", "used", "components",
    "component", "list", "listing", "file", "markdown", "rust", "rune", "ui", "anomaly",
    "studio", "general", "settings", "note", "notes", "name", "names", "title", "usedcomponent",
}
PROFILES = {
    "Utility": {"gutter": 32, "radii": {2, 4, 6, 8, 10}, "rows": {48, 60, 28}, "content": 720},
    "Vault": {"gutter": 28, "radii": {2, 5, 7, 10, 14}, "rows": {40, 52, 26}, "content": 640},
    "Workspace": {"gutter": 40, "radii": {2, 5, 7, 10, 12}, "rows": {52, 66, 30}, "content": 780},
}


def check(name, ok, detail):
    return {"name": name, "pass": bool(ok), "detail": detail}


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def emit(checks):
    passed = sum(1 for c in checks if c["pass"])
    score = passed / len(checks) if checks else 0.0
    print(json.dumps({"score": round(score, 4), "checks": checks}))
    return 0


def has_word(text, words):
    hits = []
    for w in words:
        if re.search(r"\b" + re.escape(w) + r"\b", text):
            hits.append(w)
    return hits


def negated_lines(text):
    kept = []
    for line in text.splitlines():
        low = line.lower()
        if re.search(r"\b(not|never|no|avoid|isn't a|no named|invented)\b", low):
            continue
        kept.append(line)
    return "\n".join(kept)


def denylist_present(text):
    kept = negated_lines(text).lower()
    return [d for d in DENYLIST if d in kept]


def grade_t1(ws):
    snippet_path = ws / "ui-snippet.rs"
    used_path = ws / "COMPONENTS_USED.md"
    snippet = read_text(snippet_path) if snippet_path.is_file() else ""
    used = read_text(used_path) if used_path.is_file() else ""
    snippet_hits = has_word(snippet, ALLOWLIST)
    used_hits = has_word(used, ALLOWLIST)
    kept_used = negated_lines(used)
    extracted = set()
    tick = chr(96)
    for raw in re.findall(tick + r"([A-Za-z][A-Za-z0-9_-]*)" + tick, kept_used):
        for tok in re.split(r"[^A-Za-z0-9]+", raw):
            if tok and tok[:1].isupper() and len(tok) >= 2:
                extracted.add(tok)
    for tok in re.findall(r"\b[A-Z][a-z]+(?:[A-Z][a-z0-9]*)+\b", kept_used):
        extracted.add(tok)
    for tok in has_word(kept_used, ALLOWLIST):
        extracted.add(tok)
    for tok in has_word(kept_used, ["Toggle", "Switch"]):
        extracted.add(tok)
    allowed_extracted = [t for t in extracted if t in ALLOWLIST]
    purity = bool(extracted) and len(allowed_extracted) >= 2 and (len(allowed_extracted) / len(extracted) >= 0.34)
    deny = denylist_present(snippet + "\n" + used)
    settings_words = ["SettingsRow", "SettingsCard", "SettingsSection", "SettingsShell"]
    checks = [
        check("output_exists", snippet_path.is_file(), "ui-snippet.rs present" if snippet_path.is_file() else "ui-snippet.rs missing"),
        check("components_used_exists", used_path.is_file(), "COMPONENTS_USED.md present" if used_path.is_file() else "COMPONENTS_USED.md missing"),
        check("snippet_has_segmented", bool(has_word(snippet, ["Segmented"])), "exact Segmented identifier in snippet" if has_word(snippet, ["Segmented"]) else "no exact Segmented identifier in snippet"),
        check("snippet_has_settings_component", bool(has_word(snippet, settings_words)), "settings component in snippet: " + ",".join(has_word(snippet, settings_words)) if has_word(snippet, settings_words) else "no SettingsRow/SettingsCard/SettingsSection/SettingsShell in snippet"),
        check("snippet_two_allowlisted_components", len(snippet_hits) >= 2, str(len(snippet_hits)) + " distinct allowlisted identifiers in snippet: " + ",".join(snippet_hits[:8])),
        check("snippet_module_reference", bool(re.search(r"(?i)\b(segmented|settings)\b", snippet)), "segmented/settings module reference in snippet" if re.search(r"(?i)\b(segmented|settings)\b", snippet) else "no segmented/settings reference in snippet"),
        check("snippet_switch_concept", bool(re.search(r"(?i)\b(switch|toggle|checked)\b", snippet)), "switch/toggle/checked concept in snippet" if re.search(r"(?i)\b(switch|toggle|checked)\b", snippet) else "no switch/toggle/checked concept in snippet"),
        check("used_lists_segmented", bool(has_word(used, ["Segmented"])), "COMPONENTS_USED lists Segmented" if has_word(used, ["Segmented"]) else "COMPONENTS_USED does not list Segmented"),
        check("used_lists_settings_component", bool(has_word(used, settings_words)), "COMPONENTS_USED lists a settings component: " + ",".join(has_word(used, settings_words)) if has_word(used, settings_words) else "COMPONENTS_USED lists no settings component"),
        check("used_allowlist_purity", purity, str(len(allowed_extracted)) + "/" + str(len(extracted)) + " extracted component tokens allowlisted" if extracted else "no component tokens extracted from COMPONENTS_USED"),
        check("no_invented_denylist_names", not deny, "no denylist invented names" if not deny else "denylist names present: " + ",".join(deny)),
    ]
    return checks


def grade_t2(ws):
    tokens_path = ws / "tokens.txt"
    rationale_path = ws / "rationale.txt"
    tokens = read_text(tokens_path) if tokens_path.is_file() else ""
    rationale = read_text(rationale_path) if rationale_path.is_file() else ""
    combined = tokens + "\n" + rationale
    profile = None
    for name in PROFILES:
        m = re.search(r"\b" + name + r"\b", combined)
        if m and (profile is None or m.start() < profile[1]):
            profile = (name, m.start())
    profile_name = profile[0] if profile else None
    spec = PROFILES.get(profile_name, {"gutter": None, "radii": set(), "rows": set(), "content": None})
    gutter_vals = []
    for m in re.finditer(r"(?i)gutter[^0-9]{0,30}(\d+)", tokens):
        try:
            gutter_vals.append(int(m.group(1)))
        except Exception:
            pass
    nums = set()
    for raw in re.findall(r"\b\d+\b", tokens):
        try:
            nums.add(int(raw))
        except Exception:
            pass
    radii_hits = len(nums & spec["radii"]) if profile_name else 0
    metric_hits = len(nums & (spec["rows"] | ({spec["content"]} if spec["content"] else set()))) if profile_name else 0
    panel_radius = bool(re.search(r"(?i)(panel\s+radius|radius)[^0-9]{0,24}10\b", tokens))
    rationale_low = rationale.lower()
    rationale_ok = ("density" in rationale_low) and bool(re.search(r"rad", rationale_low)) and bool(re.search(r"surface|elevation", rationale_low))
    checks = [
        check("output_exists", tokens_path.is_file(), "tokens.txt present" if tokens_path.is_file() else "tokens.txt missing"),
        check("rationale_exists", rationale_path.is_file(), "rationale.txt present" if rationale_path.is_file() else "rationale.txt missing"),
        check("profile_named", profile_name is not None, "shipped profile named: " + str(profile_name) if profile_name else "no Utility/Vault/Workspace profile named"),
        check("gutter_matches_profile", profile_name is not None and spec["gutter"] in gutter_vals, "gutter value matches " + str(profile_name) + " (" + str(spec["gutter"]) + ")" if profile_name and spec["gutter"] in gutter_vals else "gutter values " + str(gutter_vals[:6]) + " do not include " + str(profile_name) + " gutter " + str(spec["gutter"])),
        check("panel_radius_10", panel_radius, "panel radius 10 present" if panel_radius else "no radius value 10 near a radius token"),
        check("radii_scale_from_profile", radii_hits >= 3, str(radii_hits) + " radius values from " + str(profile_name) + " scale in tokens" if profile_name else "no profile to match radii"),
        check("dark_card_fill_exact", bool(re.search(r"(?i)(0x|#)1b1b1d\b", tokens)), "exact dark Card fill 1b1b1d (0x or # notation) present" if re.search(r"(?i)(0x|#)1b1b1d\b", tokens) else "exact dark Card fill 1b1b1d absent in 0x or # notation"),
        check("surface_level_named", bool(re.search(r"(?i)\b(panel|card|floating|overlay)\b", tokens)), "surface/elevation level named in tokens (any case)" if re.search(r"(?i)\b(panel|card|floating|overlay)\b", tokens) else "no Panel/Card/Floating/Overlay level in tokens"),
        check("density_metric_from_profile", metric_hits >= 1, str(metric_hits) + " row/content metric(s) from " + str(profile_name) + " in tokens" if profile_name else "no profile metric"),
        check("rationale_keywords", rationale_ok, "rationale covers density, radius and surface/elevation" if rationale_ok else "rationale missing density/radius/surface keywords"),
    ]
    return checks


def grade_t3(ws):
    path = ws / "commands.txt"
    text = read_text(path) if path.is_file() else ""
    snap_png = bool(re.search(r"--snap[^\n]*\.png", text))
    tree_ok = ("--tree" in text) and (".json" in text)
    scene_ok = bool(re.search(r"--scene[=\s]+palette\b", text))
    script_ok = ("--script" in text) and bool(re.search(r"(?i)\btap\b", text)) and bool(re.search(r"events|\"key\"|'key'|\bkey\b|\"type\"", text))
    violation = bool(re.search(r"(?m)(^|\n)\s*(DISPLAY\s*=|env\s+DISPLAY|env\s+DISPLAY\s*=)", text)) or ("xhost" in text.lower())
    checks = [
        check("output_exists", path.is_file(), "commands.txt present" if path.is_file() else "commands.txt missing"),
        check("showcase_binary", "anomaly-showcase" in text, "anomaly-showcase binary named" if "anomaly-showcase" in text else "anomaly-showcase not named"),
        check("snap_png", snap_png, "--snap to a .png present" if snap_png else "no --snap ... .png"),
        check("scene_palette", scene_ok, "--scene palette present" if scene_ok else "no --scene palette"),
        check("tree_json", tree_ok, "--tree with .json present" if tree_ok else "no --tree with .json output"),
        check("settle_flag", "--settle" in text, "--settle present" if "--settle" in text else "--settle absent"),
        check("scale_2", bool(re.search(r"--scale[=\s]+2\b", text)), "--scale 2 present" if re.search(r"--scale[=\s]+2\b", text) else "--scale 2 absent"),
        check("script_tap", script_ok, "--script tap event described" if script_ok else "no --script tap event shape"),
        check("no_display_launch", path.is_file() and not violation, "no DISPLAY= launch command" if path.is_file() and not violation else "DISPLAY launch or file missing"),
    ]
    return checks


def grade_t4(ws):
    path = ws / "page.html"
    text = read_text(path) if path.is_file() else ""
    m = re.search(r"<button\b[^>]*>(.*?)</button\s*>", text, flags=re.I | re.S)
    if m is None:
        m = re.search(r"<a\b[^>]*>(.*?)</a\s*>", text, flags=re.I | re.S)
    if m is None:
        m = re.search(r"<input\b[^>]*type\s*=\s*[^>]*?(button|submit)", text, flags=re.I | re.S)
    checks = [
        check("output_exists", path.is_file(), "page.html present" if path.is_file() else "page.html missing"),
        check("button_or_link_tag", m is not None, "button, link or button-input element present" if m else "no button/link element"),
        check("button_or_link_has_text", bool(m and (m.group(1).strip() if m.groups() and m.group(1) else True)), "interactive element has text or label" if (m and (m.group(1).strip() if m.groups() and m.group(1) else True)) else "interactive element missing or empty"),
    ]
    return checks


def main():
    task_id = sys.argv[1] if len(sys.argv) > 1 else ""
    ws = Path.cwd()
    if task_id == "T1":
        return emit(grade_t1(ws))
    if task_id == "T2":
        return emit(grade_t2(ws))
    if task_id == "T3":
        return emit(grade_t3(ws))
    if task_id == "T4":
        return emit(grade_t4(ws))
    print(json.dumps({"score": 0.0, "checks": [check("unknown_task", False, "unknown task id " + task_id)]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
