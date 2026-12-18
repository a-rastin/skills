#!/usr/bin/env python3
"""Check content.json against the extracted proposal text before building.

Usage: validate_content.py content.json proposal.txt

Checks (each failure is something to fix or to report to the user):
 * main_aim / every sub_aim appears VERBATIM in the proposal (after normalising Arabic letters,
   digits, ZWNJ and whitespace) - these two sections must never be paraphrased
 * criteria are short (explanations dropped) unless a small clarification is kept in parentheses
 * problem statement slides contain no 'keywords' text
 * variables carry exactly the 4 allowed fields; literature <= 6 with English author names
"""
import json, re, sys
from pathlib import Path

MAP = {ord(a): b for a, b in zip("يكۀةىأإآ٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "یکههیااا" + "0123456789" * 2)}

def norm(s):
    s = str(s)
    s = s.translate(MAP)
    s = s.replace("\u200c", " ").replace("\u200f", "").replace("\u200e", "")
    s = re.sub(r"[ًٌٍَُِّْـ]", "", s)
    s = re.sub(r"[\s\-–—:؛;،,.\(\)«»\"'“”]+", " ", s)
    return s.strip().lower()

def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    c = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    src = norm(Path(sys.argv[2]).read_text(encoding="utf-8"))
    bad = 0
    def fail(m):
        nonlocal bad; bad += 1; print("FAIL", m)
    def verbatim(label, t):
        if norm(t) not in src:
            fail(f"{label} not found verbatim in the proposal: {t[:70]}…")
    miss = c.get("missing") or {}
    if "main_aim" not in miss and c.get("main_aim"): verbatim("main_aim", c["main_aim"]["text"])
    if "sub_aims" not in miss:
        for i, t in enumerate(c.get("sub_aims") or []): verbatim(f"sub_aims[{i}]", t)
    for k in ("inclusion", "exclusion"):
        for t in (c.get("criteria") or {}).get(k, []):
            if len(t) > 70: fail(f"criteria.{k}: too long, drop the explanation: {t[:50]}…")
    for i, p in enumerate(c.get("problem") or []):
        blob = json.dumps(p, ensure_ascii=False)
        if re.search(r"کلید\s*واژه|کلیدواژه|keywords?", blob, re.I): fail(f"problem[{i}] mentions keywords")
    for i, v in enumerate(c.get("variables") or []):
        if set(v) != {"name", "role", "type", "measurement"}: fail(f"variables[{i}] must have exactly name, role, type, measurement")
    lit = c.get("literature") or []
    if len(lit) > 6: fail("literature has more than 6 papers")
    for r in lit:
        if re.search(r"[\u0600-\u06FF]", r["author"]): fail(f"literature author not in English: {r['author']}")
    print("OK" if not bad else f"{bad} problem(s)")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
