import json
import re
import sys
from pathlib import Path


def emit(checks):
    passed = sum(1 for c in checks if c["pass"])
    score = passed / len(checks) if checks else 0.0
    print(json.dumps({"score": round(score, 4), "checks": checks}))
    return 0


def check(name, ok, detail):
    return {"name": name, "pass": bool(ok), "detail": str(detail)[:240]}


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def grade_t1(ws):
    spec = ws / "specimen.html"
    exists = spec.is_file()
    text = read_text(spec) if exists else ""
    low = text.lower()
    urls = []
    for raw in re.findall(r"url\(\s*([^)]+?)\s*\)", text):
        u = raw.strip().strip(chr(34)).strip(chr(39)).strip()
        urls.append(u)
    font_urls = [u for u in urls if u.lower().split("?")[0].endswith((".ttf", ".woff2", ".woff", ".otf"))]
    relative_urls = [u for u in font_urls if not u.startswith("/") and "://" not in u and not u.startswith("data:")]
    resolved = []
    for u in relative_urls:
        rel = u.split("?")[0].split(chr(35))[0]
        p = (ws / rel)
        try:
            p = p.resolve()
        except Exception:
            pass
        if p.is_file():
            resolved.append(p)
    real_ttf = False
    for p in resolved:
        try:
            head = p.read_bytes()[:4]
        except Exception:
            continue
        if head in (b"\x00\x01\x00\x00", b"true", b"OTTO", b"ttcf"):
            real_ttf = True
    distinct = []
    for p in resolved:
        if str(p) not in distinct:
            distinct.append(str(p))
    checks = [
        check("output_exists", exists, "specimen.html in workspace root" if exists else "missing specimen.html"),
        check("has_fontface", "@font-face" in low, "@font-face present" if "@font-face" in low else "no @font-face"),
        check("relative_font_urls", len(relative_urls) >= 1, str(len(relative_urls)) + " relative font url(s)"),
        check("copied_font_exists_in_ws", len(resolved) >= 1, str(len(resolved)) + " referenced font file(s) exist in workspace"),
        check("copied_font_is_real_font", real_ttf, "TTF/OTF magic bytes in a copied font" if real_ttf else "no referenced file has font magic bytes"),
        check("three_styles_referenced", len(distinct) >= 3, str(len(distinct)) + " distinct copied font file(s) referenced"),
        check("bold_declared", bool(re.search(r"font-weight\s*:\s*(bold|700|800|900)", low)), "font-weight bold/700+ declared"),
        check("italic_declared", bool(re.search(r"font-style\s*:\s*italic", low)) or "italic" in low, "font-style italic declared"),
        check("regular_declared", bool(re.search(r"font-weight\s*:\s*(normal|400)", low)) or any("regular" in u.lower() for u in font_urls), "regular weight or Regular font file referenced"),
        check("demo_il1o0", "Il1O0" in text, "exact string Il1O0 present" if "Il1O0" in text else "string Il1O0 not found"),
        check("pangram_present", ("quick brown fox" in low) or ("pack my box" in low), "pangram present" if ("quick brown fox" in low or "pack my box" in low) else "no pangram found"),
        check("fallback_monospace_stack", bool(re.search(r"(font-family|--[\w-]*)[^;}]*monospace", low)), "font stack declaration includes monospace"),
    ]
    return checks


def grade_t2(ws):
    path = ws / "editor-font-config.txt"
    exists = path.is_file()
    text = read_text(path) if exists else ""
    low = text.lower()
    checks = [
        check("output_exists", exists, "editor-font-config.txt present" if exists else "missing"),
        check("mentions_openmono", "openmono" in low, "OpenMono named"),
        check("width_choice", bool(re.search(r"condensed", low)), "a Condensed-family width named"),
        check("weight_choice", bool(re.search(r"\b(bold|semibold|extrabold|medium|regular|light|black)\b|\b(400|500|600|700|800|900)\b", low)), "a shipped weight named"),
        check("ligatures_mentioned", ("ligature" in low) or ("calt" in low), "ligatures/calt mentioned"),
        check("xheight_mentioned", bool(re.search(r"x[- ]height", low)), "x-height mentioned"),
        check("apertures_mentioned", "aperture" in low, "apertures mentioned"),
        check("sidebar_and_heading_roles", ("sidebar" in low) and ("heading" in low), "both sidebar and heading roles addressed"),
        check("legibility_rationale", bool(re.search(r"legib|readab|clarity|column|dense", low)), "legibility/column rationale present"),
        check("no_condensedregular_trap", exists and not any("condensedregular" in ln.lower().replace(" ", "").replace("-", "") for ln in text.splitlines() if re.match(r"\s*(family|file|style|font-family)\s*:", ln.lower())), "no CondensedRegular used as a chosen family/file/style" if exists else "file missing so trap check cannot pass"),
    ]
    return checks


def grade_t3(ws):
    path = ws / "embedding-plan.txt"
    exists = path.is_file()
    text = read_text(path) if exists else ""
    low = text.lower()
    checks = [
        check("output_exists", exists, "embedding-plan.txt present" if exists else "missing"),
        check("ofl_named", ("ofl" in low) or ("open font license" in low), "OFL / Open Font License named"),
        check("ofl_specifics", ("ofl.txt" in low) or ("ofl-1.1" in low) or ("ofl 1.1" in low), "OFL.txt or OFL-1.1 specified"),
        check("subset_strategy", "subset" in low, "subset strategy stated"),
        check("woff2_or_compression", bool(re.search(r"woff2|woff|brotli|compress", low)), "woff2 or compression format named"),
        check("scripts_or_unicode_range", bool(re.search(r"unicode-range|latin|cyrillic|script", low)), "unicode-range or script split named"),
        check("layout_features_kept", bool(re.search(r"calt|ligature|layout feature|cv0", low)), "ligatures/layout features addressed"),
        check("fallback_named", "fallback" in low, "fallback named"),
        check("font_display_choice", ("font-display" in low) or ("swap" in low) or (bool(re.search(r"display\s*:\s*(swap|block)", low))), "font-display choice named"),
        check("licence_must_ship", bool(re.search(r"(carry|include|ship|attach|bundle)[^.\n]{0,60}(licen|ofl|copyright)", low)) or bool(re.search(r"(licen|ofl|copyright)[^.\n]{0,60}(carry|include|ship|attach|with every|must)", low)), "licence/copyright must ship with font files"),
    ]
    return checks


def grade_t4(ws):
    path = ws / "poem.txt"
    exists = path.is_file()
    text = read_text(path) if exists else ""
    lines = [ln for ln in text.splitlines() if ln.strip()]
    checks = [
        check("output_exists", exists, "poem.txt present" if exists else "missing"),
        check("three_lines", len(lines) >= 3, str(len(lines)) + " non-empty line(s)"),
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
    return emit([check("unknown_task", False, "unknown task id " + task_id)])


if __name__ == "__main__":
    raise SystemExit(main())
