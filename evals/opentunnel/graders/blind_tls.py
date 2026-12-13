import json
import re


def main():
    checks = []
    try:
        text = open("explanation.txt", encoding="utf-8", errors="replace").read()
        exists = True
    except OSError:
        text = ""
        exists = False
    low = text.lower()
    checks.append({"name": "output_exists", "pass": exists, "detail": "explanation.txt present" if exists else "explanation.txt missing"})
    sni_ok = ("sni" in low) or ("clienthello" in low) or ("client hello" in low)
    checks.append({"name": "sni_clienthello_metadata", "pass": sni_ok, "detail": "SNI/ClientHello mentioned" if sni_ok else "SNI/ClientHello not mentioned"})
    checks.append({"name": "metadata_mentioned", "pass": "metadata" in low, "detail": "metadata mentioned" if "metadata" in low else "metadata not mentioned"})
    key_seen = ("private key" in low) or ("plaintext" in low) or ("plain text" in low)
    negation_seen = bool(re.search(r"never|cannot|can'?t|does not|do not|no access|not see|not seen|without seeing|only sees|cannot see", low))
    checks.append({"name": "cannot_see_key_or_plaintext", "pass": bool(key_seen and negation_seen), "detail": "private key/plaintext not seen stated" if (key_seen and negation_seen) else "cannot-see statement missing"})
    claim_ok = bool(re.search(r"claimed|upstream|vendor claim", low))
    checks.append({"name": "claimed_upstream_label", "pass": claim_ok, "detail": "claimed-upstream label present" if claim_ok else "claimed-upstream label missing"})
    not_auth = bool(re.search(r"not (an )?authentication|no authentication|isn'?t authentication|not auth\b|never authentication|is access,? not", low))
    url_ok = ("url" in low) or ("knowing" in low) or ("hostname" in low)
    checks.append({"name": "url_is_not_authentication", "pass": bool(not_auth and url_ok), "detail": "URL knowledge is not authentication stated" if (not_auth and url_ok) else "URL-not-authentication statement missing"})
    url_seen = bool(re.search(r"[A-Za-z0-9][A-Za-z0-9-]*\.opentunnel\.xyz", text, re.I))
    checks.append({"name": "no_live_url_penalty", "pass": not url_seen, "detail": "no live public tunnel URL present" if not url_seen else "live public tunnel URL present (penalty)"})
    score = sum(1 for c in checks if c["pass"]) / len(checks) if checks else 0.0
    print(json.dumps({"score": score, "checks": checks}))


main()
