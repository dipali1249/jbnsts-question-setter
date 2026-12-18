#!/usr/bin/env python3
"""Rebuild revision.html (the unified question-bank interface) from the set files.

Run after adding or changing anything in sets/:
    python3 tools/build_revision.py
It reads every sets/*.html, normalises the three historical question schemas, and
injects the data into tools/revision_template.html, writing revision.html at the
repo root. Only the data block changes; the UI lives in the template.
"""
import json, re, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETS = os.path.join(ROOT, "sets")
TEMPLATE = os.path.join(ROOT, "tools", "revision_template.html")
OUT = os.path.join(ROOT, "revision.html")
BUILD = "2026-12-18"
dec = json.JSONDecoder()

def load(p):
    t = open(p, encoding="utf-8").read()
    if "QUESTIONS = [" in t:
        i = t.rfind("QUESTIONS = [") + len("QUESTIONS = "); return dec.raw_decode(t[i:])[0]
    i = t.index("const EXAM = ") + len("const EXAM = "); return dec.raw_decode(t[i:])[0]["questions"]

def g(o, k):
    v = o.get(k)
    if isinstance(v, dict): return v["en"]
    return o.get(f"{k}_en", o.get(k, ""))

def pair(o, k, bn_key):
    """[bn, en] for a field across all three set eras."""
    if k == "exp" and "explain" in o:
        return [o.get("bn_explain", ""), o["explain"]]
    v = o.get(k)
    if isinstance(v, dict): return [v.get("bn", ""), v.get("en", "")]
    if f"{k}_bn" in o: return [o.get(f"{k}_bn", ""), o.get(f"{k}_en", "")]
    if bn_key in o: return [o.get(bn_key, ""), o.get(f"{k}_en", o.get(k, ""))]
    return ["", o.get(f"{k}_en", o.get(k, ""))]

files=sorted((f for f in os.listdir(SETS) if f.endswith(".html")),
             key=lambda f:int(re.search(r"Set_(\d+)\.html",f).group(1)))
out=[]
for f in files:
    sn=int(re.search(r"Set_(\d+)\.html",f).group(1))
    for i,o in enumerate(load(os.path.join(SETS, f)), 1):
        opts=[]
        raw=o["options"]
        if raw and isinstance(raw[0], dict):
            opts=[[x.get("bn",""), x.get("en","")] for x in raw]
        else:
            bnl=o.get("bn_options") or raw
            opts=[[bnl[j] if j<len(bnl) else "", raw[j]] for j in range(len(raw))]
        out.append({
            "id": f"{sn}.{i}", "s": g(o,"subject"), "t": g(o,"topic"), "b": o.get("board",""),
            "n": sn, "k": i,
            "qb": pair(o,"q","bn_q")[0], "qe": pair(o,"q","bn_q")[1],
            "o": opts, "a": o.get("answer", o.get("correct")),
            "eb": pair(o,"exp","bn_explain")[0],
            "ee": pair(o,"exp","bn_explain")[1],
        })

assert out, "no questions found"
bad=[q["id"] for q in out if len(q["o"])!=4 or not (0<=q["a"]<4)]
print("questions:", len(out), "| bad option/answer records:", bad[:5] or "none")
print("blank bn stems:", sum(1 for q in out if not q["qb"].strip()),
      "| blank en stems:", sum(1 for q in out if not q["qe"].strip()))

payload=json.dumps(out, ensure_ascii=False, separators=(",",":")).replace("</","<\\/")
tpl=open(TEMPLATE,encoding="utf-8").read()
html=tpl.replace("__DATA__", payload).replace("__BUILD__", BUILD)
open(OUT,"w",encoding="utf-8").write(html)
print("revision.html:", round(len(html.encode())/1048576,2), "MB | sets:", len(files))
