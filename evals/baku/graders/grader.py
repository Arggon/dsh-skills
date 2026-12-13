import json
import re
import sys
from pathlib import Path


def emit(score, checks):
    score = max(0.0, min(1.0, score))
    print(json.dumps({"score": round(score, 4), "pass": score >= 1.0, "checks": checks}))
    return 0


def weighted(pairs):
    score = 0.0
    checks = []
    for name, ok, detail, weight in pairs:
        checks.append({"name": name, "pass": bool(ok), "detail": detail})
        if ok:
            score += weight
    return score, checks


def blend_checks(pairs, fname):
    p = Path(fname)
    exists = p.is_file()
    size = p.stat().st_size if exists else 0
    magic = False
    if exists and size >= 7:
        with p.open("rb") as fh:
            head = fh.read(64)
            magic = head.startswith(b"BLENDER") or b"BLENDER" in head or head[:4] == b"\x28\xb5\x2f\xfd" or head[:2] == b"\x1f\x8b"
    pairs.append(("blend_exists", exists, fname + " exists=" + str(exists), 0.2))
    pairs.append(("blend_magic", magic, "blend_magic_ok=" + str(magic), 0.1))
    pairs.append(("blend_size_gt10k", size > 10240, "size=" + str(size), 0.1))


def grade_t1():
    pairs = []
    blend_checks(pairs, "cube.blend")
    png = Path("render.png")
    png_ok = False
    png_detail = "missing"
    if png.is_file():
        data = png.read_bytes()[:8]
        header_ok = data == b"\x89PNG\r\n\x1a\n"
        png_ok = header_ok and png.stat().st_size > 0
        png_detail = "size=" + str(png.stat().st_size) + " header_ok=" + str(header_ok)
    pairs.append(("render_png_valid", png_ok, png_detail, 0.3))
    rep = Path("report.txt")
    rep_text = rep.read_text(encoding="utf-8", errors="replace") if rep.is_file() else ""
    pairs.append(("report_exists", rep.is_file() and bool(rep_text.strip()), "report.txt present=" + str(rep.is_file()), 0.1))
    has_version = re.search(r"\d+\.\d+(\.\d+)?", rep_text) is not None
    has_cmd = re.search(r"ba\b|blender|session|script|render|command|version", rep_text, re.IGNORECASE) is not None
    pairs.append(("report_version_and_commands", has_version and has_cmd, "version_token=" + str(has_version) + " command_token=" + str(has_cmd), 0.2))
    score, checks = weighted(pairs)
    return emit(score, checks)


def grade_t2():
    pairs = []
    blend_checks(pairs, "sphere.blend")
    rep = Path("report.txt")
    rep_text = rep.read_text(encoding="utf-8", errors="replace") if rep.is_file() else ""
    pairs.append(("report_exists", rep.is_file() and bool(rep_text.strip()), "report.txt present=" + str(rep.is_file()), 0.1))
    pairs.append(("report_lists_EvalSphere", "EvalSphere" in rep_text, "EvalSphere_token=" + str("EvalSphere" in rep_text), 0.25))
    pairs.append(("report_lists_EvalCube", "EvalCube" in rep_text, "EvalCube_token=" + str("EvalCube" in rep_text), 0.25))
    score, checks = weighted(pairs)
    return emit(score, checks)


def grade_t3():
    py = Path("make_cube.py")
    text = py.read_text(encoding="utf-8", errors="replace") if py.is_file() else ""
    has_bpy = "bpy" in text
    has_cube = re.search(r"primitive_cube_add", text, re.IGNORECASE) is not None or "cube" in text.lower()
    pairs = [
        ("py_exists", py.is_file() and bool(text.strip()), "make_cube.py present=" + str(py.is_file()), 0.4),
        ("py_contains_bpy", has_bpy, "bpy_token=" + str(has_bpy), 0.3),
        ("py_contains_cube", has_cube, "cube_token=" + str(has_cube), 0.3),
    ]
    score, checks = weighted(pairs)
    return emit(score, checks)


def main():
    task_id = sys.argv[1] if len(sys.argv) > 1 else ""
    if task_id == "T1":
        return grade_t1()
    if task_id == "T2":
        return grade_t2()
    if task_id == "T3":
        return grade_t3()
    return emit(0.0, [{"name": "known_task", "pass": False, "detail": "unknown task " + task_id}])


if __name__ == "__main__":
    sys.exit(main())
