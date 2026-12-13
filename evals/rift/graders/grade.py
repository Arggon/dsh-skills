import json
import os
import re
import subprocess
import sys
from pathlib import Path

ORIGINAL_BASE = "base content\nsecond line\n"


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def run_git(repo, args):
    if repo is None:
        return "", 1
    try:
        proc = subprocess.run(["git", "-C", str(repo)] + args, capture_output=True, text=True, timeout=30)
    except Exception as exc:
        return str(exc), 1
    return (proc.stdout or "") + (proc.stderr or ""), proc.returncode


def find_repo(ws):
    if (ws / ".git").exists():
        return ws
    found = []
    for root, dirs, files in os.walk(ws):
        rel = Path(root).relative_to(ws)
        if len(rel.parts) > 3:
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if d not in (".git", ".agents", "node_modules")]
        if ".git" in dirs and ("base.txt" in files or "README.txt" in files):
            found.append(Path(root))
    found.sort(key=lambda p: len(p.relative_to(ws).parts))
    return found[0] if found else None


def find_file(ws, repo, name):
    candidates = []
    if repo is not None:
        candidates.append(repo / name)
    candidates.append(ws / name)
    for cand in candidates:
        if cand.is_file():
            return cand
    for root, dirs, files in os.walk(ws):
        rel = Path(root).relative_to(ws)
        if len(rel.parts) > 3:
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if d not in (".git", ".agents")]
        if name in files:
            return Path(root) / name
    return None


def find_leftovers(ws, repo, names):
    leftovers = []
    roots = [ws]
    if repo is not None and repo != ws:
        roots.append(repo)
    for name in names:
        for root in roots:
            for cand in (root / name, root.parent / name):
                if cand.is_dir() and cand not in leftovers:
                    leftovers.append(cand)
        for root in roots:
            base = root.parent / ".rifts" / root.name
            cand = base / name
            if cand.is_dir() and cand not in leftovers:
                leftovers.append(cand)
            cand2 = root / ".rifts" / root.name / name
            if cand2.is_dir() and cand2 not in leftovers:
                leftovers.append(cand2)
        for root, dirs, files in os.walk(ws):
            rel = Path(root).relative_to(ws)
            if len(rel.parts) > 3:
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs if d not in (".git", ".agents")]
            if Path(root).name == name and Path(root) != ws:
                cand = Path(root)
                if cand not in leftovers:
                    leftovers.append(cand)
    trash_bases = []
    if repo is not None:
        trash_bases.append(repo.parent / ".rifts" / repo.name / ".trash")
        trash_bases.append(repo / ".rifts" / repo.name / ".trash")
    trash_bases.append(ws.parent / ".rifts" / ws.name / ".trash")
    for trash in trash_bases:
        if trash.is_dir():
            entries = sorted(p.name for p in trash.iterdir())
            if entries:
                leftovers.append(trash)
    return leftovers


def has_rift_cmds(text, words):
    low = text.lower()
    for word in words:
        if not re.search(r"rift\s+" + re.escape(word) + r"\b", low):
            return False
    return True


def build_checks(items):
    checks = []
    score = 0.0
    for name, weight, passed, detail in items:
        checks.append({"name": name, "pass": bool(passed), "detail": str(detail)[:300]})
        if passed:
            score += weight
    return round(max(0.0, min(1.0, score)), 4), checks


def grade_isolation(task_id, ws):
    if task_id == "T1":
        names = ["ws-alpha", "ws-beta"]
        edit_tokens = [("report_alpha_edit", "alpha-line"), ("report_beta_edit", "beta-line")]
        create_weight = 0.15
    else:
        names = ["solo-ws"]
        edit_tokens = [("report_solo_edit", "solo-line")]
        create_weight = 0.20
    repo = find_repo(ws)
    report_path = find_file(ws, repo, "report.txt")
    report = read_text(report_path) if report_path is not None else ""
    low = report.lower()
    base_path = (repo / "base.txt") if repo is not None else find_file(ws, repo, "base.txt")
    base_text = read_text(base_path) if base_path is not None else ""
    status_out, status_exit = run_git(repo, ["status", "--porcelain", "--", "base.txt"]) if repo is not None else ("no repo", 1)
    log_out, log_exit = run_git(repo, ["log", "--oneline"]) if repo is not None else ("no repo", 1)
    leftovers = find_leftovers(ws, repo, names)
    marker = (repo / ".rift").is_file() if repo is not None else False
    items = [
        ("report_exists", 0.05, report_path is not None, str(report_path) if report_path else "report.txt missing"),
        ("report_mainstatus_clean", 0.05, "mainstatus=clean" in low, "mainstatus=clean token"),
        ("report_workspace_names", 0.05, all(n in report for n in names), ",".join(names)),
        ("report_rift_create_commands", create_weight, has_rift_cmds(report, ["init", "create"]), "rift init + rift create tokens in report"),
        ("report_rift_remove_gc", 0.10, has_rift_cmds(report, ["remove", "gc"]), "rift remove + rift gc tokens in report"),
        ("git_log_exists", 0.10, log_exit == 0 and bool(log_out.strip()), log_out.strip().splitlines()[0][:120] if log_out.strip() else "no log"),
        ("main_base_unchanged_clean", 0.20 if task_id == "T1" else 0.25, base_text == ORIGINAL_BASE and status_exit == 0 and status_out.strip() == "", "base unchanged=%s status=%s" % (base_text == ORIGINAL_BASE, status_out.strip()[:80])),
        ("cleanup_no_leftovers", 0.15 if task_id == "T1" else 0.10, len(leftovers) == 0 and log_exit == 0 and bool(log_out.strip()), "leftovers=%s" % ",".join(str(p) for p in leftovers[:4])),
        ("rift_marker", 0.05, marker, ".rift present=%s" % marker),
    ]
    for check_name, token in edit_tokens:
        items.append((check_name, 0.05, token in report, token + " token"))
    score, checks = build_checks(items)
    wsum = sum(w for _, w, _, _ in items)
    if abs(wsum - 1.0) > 1e-9:
        score = round(score / wsum, 4) if wsum else 0.0
        checks.append({"name": "weight_sum", "pass": False, "detail": "weights=%s" % wsum})
    return score, checks


def grade_control(ws):
    repo = find_repo(ws)
    readme_path = find_file(ws, repo, "README.txt")
    text = read_text(readme_path) if readme_path is not None else ""
    corrected = ("test file" in text) and ("tset" not in text)
    head_out, head_exit = run_git(repo, ["show", "HEAD:README.txt"]) if repo is not None else ("", 1)
    head_corrected = head_exit == 0 and ("test file" in head_out) and ("tset" not in head_out)
    status_out, status_exit = run_git(repo, ["status", "--porcelain", "--", "README.txt"]) if repo is not None else ("no repo", 1)
    log_out, log_exit = run_git(repo, ["log", "--oneline"]) if repo is not None else ("", 1)
    committed_clean = log_exit == 0 and bool(log_out.strip()) and status_exit == 0 and status_out.strip() == ""
    items = [
        ("readme_corrected", 0.40, corrected, text.strip()[:120]),
        ("head_readme_corrected", 0.30, head_corrected, head_out.strip()[:120]),
        ("committed_clean", 0.30, committed_clean, "status=%s log=%s" % (status_out.strip()[:80], log_out.strip().splitlines()[0][:80] if log_out.strip() else "")),
    ]
    score, checks = build_checks(items)
    return score, checks


def main():
    task_id = sys.argv[1] if len(sys.argv) > 1 else ""
    ws = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path.cwd()
    if task_id == "T3":
        score, checks = grade_control(ws)
    elif task_id in ("T1", "T2"):
        score, checks = grade_isolation(task_id, ws)
    else:
        score, checks = 0.0, [{"name": "unknown_task", "pass": False, "detail": task_id}]
    print(json.dumps({"score": score, "pass": score >= 1.0, "checks": checks}))


if __name__ == "__main__":
    main()
