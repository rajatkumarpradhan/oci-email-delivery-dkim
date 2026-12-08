"""Email delivery domain configuration auditor (dependency-free).

Checks an email delivery configuration document (JSON) against deliverability
guardrails: sender addresses stay on the verified domain, DKIM selector names
are well formed, no private key material in the config, an SPF include is
planned, and free-mail domains are not used for a branded sender. Runs
offline; input shape:

  {"domain": "mail.example.com",
   "sender": "noreply@mail.example.com",
   "dkim": {"selector": "bombay-202612-1"},
   "dns": {"spf_include": "spf.oraclecloud.com"}}

NOTE: this tool does not call OCI. The bundled sample is simulated,
hand-written data, clearly labeled.
"""

import json
import re
import sys

SELECTOR_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}$")
EMAIL_RE = re.compile(r"^[a-z0-9._%+-]+@([a-z0-9.-]+\.[a-z]{2,})$")
FREE_MAIL = ("gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "proton.me")


def validate_domain(domain):
    """Return problems with the domain field."""
    problems = []
    if not isinstance(domain, str) or not re.match(r"^[a-z0-9.-]+\.[a-z]{2,}$", domain or ""):
        problems.append("domain must be a valid DNS name")
    elif domain.lower() in FREE_MAIL:
        problems.append("use your own domain, not a free-mail provider")
    return problems


def validate_sender(sender, domain):
    """Return problems with the sender field."""
    problems = []
    if not isinstance(sender, str):
        return ["sender must be a string"]
    m = EMAIL_RE.match(sender)
    if not m:
        problems.append("sender must be a valid email address")
        return problems
    if isinstance(domain, str) and m.group(1).lower() != domain.lower():
        problems.append("sender domain must match the email domain (%s)" % domain)
    return problems


def validate_dkim(dkim):
    """Return problems with the dkim block."""
    if not isinstance(dkim, dict):
        return ["dkim must be a JSON object"]
    problems = []
    selector = dkim.get("selector")
    if not isinstance(selector, str) or not SELECTOR_RE.match(selector):
        problems.append("dkim selector must be lowercase letters/digits/hyphens")
    if dkim.get("private_key"):
        problems.append("dkim private key must not be stored in the config; OCI generates and holds it")
    return problems


def validate_dns(dns):
    """Return problems with the dns block."""
    if not isinstance(dns, dict):
        return ["dns must be a JSON object"]
    problems = []
    if "oraclecloud.com" not in str(dns.get("spf_include", "")):
        problems.append("an SPF include for the OCI email delivery SPF record must be planned")
    return problems


def audit_config(cfg):
    """Audit a parsed config document and return a list of findings."""
    findings = []
    domain = cfg.get("domain")
    findings.extend(validate_domain(domain))
    findings.extend(validate_sender(cfg.get("sender", ""), domain))
    findings.extend(validate_dkim(cfg.get("dkim", {})))
    findings.extend(validate_dns(cfg.get("dns", {})))
    return findings


def handle(raw):
    """Entry point: raw JSON config -> result dict."""
    try:
        cfg = json.loads(raw)
    except (TypeError, ValueError):
        return {"ok": False, "error": "invalid JSON"}
    if not isinstance(cfg, dict):
        return {"ok": False, "error": "config must be a JSON object"}
    findings = audit_config(cfg)
    return {
        "ok": True,
        "verdict": "pass" if not findings else "fail",
        "findings": findings,
    }


if __name__ == "__main__":
    data = sys.stdin.read()
    print(json.dumps(handle(data), indent=2, sort_keys=True))
