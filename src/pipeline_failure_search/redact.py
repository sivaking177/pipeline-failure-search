"""Scrub obvious secrets out of logs before indexing.

Pipeline logs love leaking connection strings. This is deliberately
conservative: better to mangle a harmless token than index a password.
"""
import re
PATTERNS = [
    (re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*\S+"), r"\1=[redacted]"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "[redacted-aws-key]"),
    (re.compile(r"(?i)bearer\s+[a-z0-9._-]+"), "bearer [redacted]"),
]
def redact(text):
    for pat, repl in PATTERNS:
        text = pat.sub(repl, text)
    return text
