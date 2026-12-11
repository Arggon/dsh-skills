#!/usr/bin/env python3
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]")
EXT_TAG_RE = re.compile(r"<(link|script|img|source|video|audio|iframe)\b[^>]*>", re.I)
ATTR_RE = re.compile(r"(?:src|href|poster)\s*=\s*[\"']([^\"']+)[\"']", re.I)
ATTR_RE2 = re.compile(r"(?:src|href|poster)\s*=\s*([^\s>]+)", re.I)


def external_evidence(text):
    hits = []
    for m in EXT_TAG_RE.finditer(text):
        tag = m.group(0)
        for am in list(ATTR_RE.finditer(tag)) + list(ATTR_RE2.finditer(tag)):
            url = am.group(1).strip().strip(chr(34)).strip(chr(39))
            if url.lower().startswith(("http://", "https://", "//")):
                hits.append(url)
    for m in re.finditer(r"url\(\s*[\"']?\s*(https?:)?//", text, re.I):
        hits.append(m.group(0)[:60])
    for m in re.finditer(r"@import\s+[\"']?\s*(https?:)?//", text, re.I):
        hits.append(m.group(0)[:60])
    return hits


class ControlParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.label_fors = []
        self.control_ids = set()

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "label" and d.get("for"):
            self.label_fors.append(d["for"])
        if tag in ("input", "select", "textarea") and d.get("id"):
            self.control_ids.add(d["id"])


def grade_task(task, workspace, base_dir):
    workspace = Path(workspace)
    out_rel = task["output_path"]
    out_path = workspace / out_rel
    checks = []

    def add(name, passed, evidence):
        checks.append({"name": name, "passed": bool(passed), "evidence": str(evidence)[:300]})

    exists = out_path.is_file()
    add("output_exists", exists, out_rel if exists else "missing " + out_rel)
    text = out_path.read_text(encoding="utf-8", errors="replace") if exists else ""

    for s in task.get("required_strings", []):
        add("required_string:" + s, s in text, "found" if s in text else "absent")
    for s in task.get("forbidden_substrings", []):
        add("forbidden_substring:" + s, s not in text, "absent" if s not in text else "present")

    add("lang_attr", bool(re.search(r"<html\b[^>]*\blang\s*=", text, re.I)), "present" if re.search(r"<html\b[^>]*\blang\s*=", text, re.I) else "no lang on html")
    if task.get("require_h1", True):
        add("h1_present", bool(re.search(r"<h1\b", text, re.I)), "h1 found" if re.search(r"<h1\b", text, re.I) else "no h1")
    add("inline_style", bool(re.search(r"<style\b", text, re.I)), "style block" if re.search(r"<style\b", text, re.I) else "no style block")
    has_root = bool(re.search(r":root\s*\{[^}]*--", text))
    add("root_vars", has_root, ":root custom properties" if has_root else "no :root custom property")

    min_svg = int(task.get("min_svg", 0))
    svg_count = len(re.findall(r"<svg\b", text, re.I))
    add("min_svg:" + str(min_svg), svg_count >= min_svg, "svg count=" + str(svg_count))

    ext = external_evidence(text)
    add("no_external_resources", not ext, ", ".join(ext[:3]) if ext else "no external resource refs")

    mod_re = r"type\s*=\s*[\"']module[\"']"
    add("no_type_module", not re.search(mod_re, text, re.I), "type=module present" if re.search(mod_re, text, re.I) else "no module script")
    has_fetch = bool(re.search(r"fetch\s*\(", text)) or "XMLHttpRequest" in text
    add("no_fetch_or_xhr", not has_fetch, "fetch/XHR present" if has_fetch else "no fetch/XHR")
    has_parent = ("../" in text) or ((".." + chr(92)) in text)
    add("no_parent_path", not has_parent, "parent path present" if has_parent else "no parent path")
    emoji_hit = EMOJI_RE.search(text)
    add("no_emoji", emoji_hit is None, ("emoji U+" + format(ord(emoji_hit.group(0)), "04X")) if emoji_hit else "no emoji pictographs")

    for item in task.get("required_regex", []):
        pat = item["pattern"]
        ok = bool(re.search(pat, text))
        add("required_regex:" + item["name"], ok, pat if not ok else "matched")

    min_rows = int(task.get("table_min_rows", 0))
    if min_rows > 0:
        rows = [r for r in re.findall(r"<tr\b.*?</tr>", text, re.I | re.S) if "<td" in r.lower()]
        add("table_min_rows:" + str(min_rows), len(rows) >= min_rows, "data rows=" + str(len(rows)))

    min_slides = int(task.get("min_slides", 0))
    if min_slides > 0:
        n = len(re.findall(r"<section\b[^>]*class=\"[^\"]*\bslide\b", text, re.I))
        add("min_slides:" + str(min_slides), n >= min_slides, "slides=" + str(n))
    min_notes = int(task.get("min_notes", 0))
    if min_notes > 0:
        n = len(re.findall(r"<aside\b[^>]*class=\"[^\"]*notes\b", text, re.I)) + len(re.findall(r"data-speaker-notes", text, re.I))
        add("min_notes:" + str(min_notes), n >= min_notes, "notes=" + str(n))

    label_fors = task.get("label_fors", [])
    if label_fors:
        parser = ControlParser()
        parser.feed(text)
        missing = [x for x in label_fors if x not in parser.label_fors or x not in parser.control_ids]
        add("labels_match_inputs", not missing, "missing=" + ",".join(missing) if missing else "labels match control ids " + ",".join(label_fors))

    if task.get("require_validation_js"):
        low = text.lower()
        has_submit = ("addEventListener" in text and "submit" in low) or "onsubmit" in low
        has_guard = ("preventdefault" in low) or ("checkvalidity" in low) or ("reportvalidity" in low)
        has_error = "error" in low
        add("validation_js", has_submit and has_guard and has_error, "submit=" + str(has_submit) + " guard=" + str(has_guard) + " error=" + str(has_error))

    if task.get("compare_to_fixture"):
        fixture_rel = task.get("fixture_relative", "fixtures/T5/input.html")
        ws_fixture = workspace / "fixture" / "input.html"
        fixture_path = ws_fixture if ws_fixture.is_file() else Path(base_dir) / fixture_rel
        if fixture_path.is_file() and exists:
            other = fixture_path.read_text(encoding="utf-8", errors="replace")
            add("differs_from_fixture", text.strip() != other.strip(), "output differs from fixture" if text.strip() != other.strip() else "output identical to fixture")
        else:
            add("differs_from_fixture", False, "fixture not found at " + str(fixture_path))

    for rel in task.get("secondary_outputs", []):
        p = workspace / rel
        add("secondary_exists:" + rel, p.is_file(), rel + (" present" if p.is_file() else " missing"))

    total = len(checks)
    passed = sum(1 for c in checks if c["passed"])
    pass_rate = round(passed / total, 4) if total else 0.0
    return {"task": task["id"], "output_path": out_rel, "pass": bool(exists and passed == total and total > 0), "pass_rate": pass_rate, "checks": checks}


def load_tasks(base_dir):
    data = json.loads((Path(base_dir) / "tasks.json").read_text(encoding="utf-8"))
    return {t["id"]: t for t in data["tasks"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Deterministic grader for design eval tasks")
    ap.add_argument("--task", required=True, help="Task id, e.g. T1")
    ap.add_argument("--workspace", required=True, help="Workspace dir containing the output path")
    ap.add_argument("--tasks", default=None, help="Path to tasks.json (default: beside this file)")
    args = ap.parse_args(argv)
    base_dir = Path(args.tasks).resolve().parent if args.tasks else Path(__file__).resolve().parent
    tasks = load_tasks(base_dir)
    if args.task not in tasks:
        print(json.dumps({"pass": False, "error": "unknown task " + args.task}))
        return 2
    result = grade_task(tasks[args.task], args.workspace, base_dir)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
