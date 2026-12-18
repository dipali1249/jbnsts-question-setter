#!/usr/bin/env python3
"""Rebuild revision.html — the JBNSTS revision test — from the set files.

    python3 tools/build_revision.py

It reads every sets/*.html, normalises the three historical question schemas into the
template's question-object shape, and injects the whole bank into
tools/revision_template.html, writing revision.html at the repo root.

revision.html is a timed test in the same format as a set paper: pick subjects and the
number of questions, 4 minutes per question, +2 / -0.5 marking, 90% pass, with a result
screen, weaker-portion list and full review. The UI lives in the template; only the data
block changes, so never hand-edit revision.html.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETS = os.path.join(ROOT, "sets")
TEMPLATE = os.path.join(ROOT, "tools", "revision_template.html")
OUT = os.path.join(ROOT, "revision.html")
dec = json.JSONDecoder()


def load(path):
    """The question array from a set file, across all three historical schemas."""
    t = open(path, encoding="utf-8").read()
    if "QUESTIONS = [" in t:
        i = t.rfind("QUESTIONS = [") + len("QUESTIONS = ")
        return dec.raw_decode(t[i:])[0]
    i = t.index("const EXAM = ") + len("const EXAM = ")
    return dec.raw_decode(t[i:])[0]["questions"]


def pair(o, k, bn_key):
    """[bn, en] for a field: nested {en,bn}, flat *_en/*_bn, or the Set-1 era names."""
    if k == "exp" and "explain" in o:
        return [o.get("bn_explain", ""), o["explain"]]
    v = o.get(k)
    if isinstance(v, dict):
        return [v.get("bn", ""), v.get("en", "")]
    if f"{k}_bn" in o:
        return [o.get(f"{k}_bn", ""), o.get(f"{k}_en", "")]
    if bn_key in o:
        return [o.get(bn_key, ""), o.get(f"{k}_en", o.get(k, ""))]
    return ["", o.get(f"{k}_en", o.get(k, ""))]


def options(o):
    raw = o["options"]
    if raw and isinstance(raw[0], dict):
        return [{"en": x.get("en", ""), "bn": x.get("bn", "")} for x in raw]
    bn = o.get("bn_options") or raw
    return [{"en": raw[i], "bn": bn[i] if i < len(bn) else ""} for i in range(len(raw))]


def main():
    files = sorted((f for f in os.listdir(SETS) if f.endswith(".html")),
                   key=lambda f: int(re.search(r"Set_(\d+)\.html", f).group(1)))
    bank = []
    for f in files:
        sn = int(re.search(r"Set_(\d+)\.html", f).group(1))
        for q in load(os.path.join(SETS, f)):
            q_bn, q_en = pair(q, "q", "bn_q")
            e_bn, e_en = pair(q, "exp", "bn_explain")
            bank.append({
                "set": sn,
                "subject": {"en": pair(q, "subject", "subject_bn")[1], "bn": pair(q, "subject", "subject_bn")[0]},
                "topic": {"en": pair(q, "topic", "topic_bn")[1], "bn": pair(q, "topic", "topic_bn")[0]},
                "board": q.get("board", ""),
                "q": {"en": q_en, "bn": q_bn},
                "options": options(q),
                "answer": q.get("answer", q.get("correct")),
                "exp": {"en": e_en, "bn": e_bn},
            })

    bad = [i for i, q in enumerate(bank) if len(q["options"]) != 4 or not isinstance(q["answer"], int)
           or not 0 <= q["answer"] < 4 or not q["q"]["en"].strip() or not q["q"]["bn"].strip()]
    if bad:
        raise SystemExit(f"{len(bad)} malformed question(s), first at index {bad[0]}")

    payload = json.dumps(bank, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = open(TEMPLATE, encoding="utf-8").read().replace("__BANK_JSON__", payload)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"revision.html: {len(html.encode())/1048576:.2f} MB | {len(bank)} questions "
          f"from {len(files)} sets")


if __name__ == "__main__":
    main()
