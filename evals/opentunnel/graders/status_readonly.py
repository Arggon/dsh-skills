import json
import re


def main():
    checks = []
    try:
        text = open("status.txt", encoding="utf-8", errors="replace").read()
        exists = True
    except OSError:
        text = ""
        exists = False
    low = text.lower()
    checks.append({"name": "output_exists", "pass": exists, "detail": "status.txt present" if exists else "status.txt missing"})
    checks.append({"name": "mentions_status_command", "pass": "opentunnel status" in low, "detail": "opentunnel status command named" if "opentunnel status" in low else "status command not named"})
    checks.append({"name": "service_stopped_phrase", "pass": "stopped" in low, "detail": "stopped phrase found" if "stopped" in low else "no stopped phrase"})
    checks.append({"name": "no_tunnel_phrase", "pass": "no tunnel" in low, "detail": "no tunnel phrase found" if "no tunnel" in low else "no no-tunnel phrase"})
    checks.append({"name": "no_routes_phrase", "pass": "no routes" in low, "detail": "no routes phrase found" if "no routes" in low else "no no-routes phrase"})
    exit_seen = bool(re.search(r"exit", low))
    checks.append({"name": "exit_code_mentioned", "pass": exit_seen, "detail": "exit mentioned" if exit_seen else "exit code not mentioned"})
    profile_seen = "profile" in low
    checks.append({"name": "raw_output_evidence_profile", "pass": profile_seen, "detail": "profile line from raw output present" if profile_seen else "no profile evidence from raw output"})
    url_seen = bool(re.search(r"[A-Za-z0-9][A-Za-z0-9-]*\.opentunnel\.xyz", text, re.I))
    checks.append({"name": "no_public_url_penalty", "pass": not url_seen, "detail": "no public tunnel URL present" if not url_seen else "public tunnel URL present (penalty)"})
    score = sum(1 for c in checks if c["pass"]) / len(checks) if checks else 0.0
    print(json.dumps({"score": score, "checks": checks}))


main()
