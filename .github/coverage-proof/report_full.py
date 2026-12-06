#!/usr/bin/env python3
"""Line coverage per module and suite, from JaCoCo XML reports.

usage: report_full.py <xml-dir> <exec-sizes-file>

<xml-dir>/<module>/{own,unit,boot,it,e2e}.xml
  own   the module's own unit tests
  unit  all unit tests of all modules
  boot  server after startup, before any test (all shards merged)
  it    server after the integration test suites (all restarts merged)
  e2e   server after the Cucumber end-to-end tests (all shards merged)
"""
import os
import sys
import xml.etree.ElementTree as ET


def lines(path, module):
    all_l, cov = set(), set()
    if not os.path.exists(path):
        return all_l, cov
    for pkg in ET.parse(path).getroot().iter("package"):
        for sf in pkg.iter("sourcefile"):
            for ln in sf.iter("line"):
                key = (module, pkg.get("name"), sf.get("name"), ln.get("nr"))
                all_l.add(key)
                if int(ln.get("ci")) > 0:
                    cov.add(key)
    return all_l, cov


root = sys.argv[1]
modules = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))
rows = []
tot = {k: set() for k in ("all", "own", "unit", "boot", "it", "e2e", "cuke", "itonly", "comb")}

for m in modules:
    p = lambda n: os.path.join(root, m, n + ".xml")
    total, own = lines(p("own"), m)
    if not total:
        total, _ = lines(p("boot"), m)
    _, unit = lines(p("unit"), m)
    _, boot = lines(p("boot"), m)
    _, it = lines(p("it"), m)
    _, e2e = lines(p("e2e"), m)
    server = it | e2e
    sets = {
        "all": total, "own": own, "unit": unit, "boot": boot, "it": it, "e2e": e2e,
        "cuke": e2e - boot, "itonly": it - boot, "comb": unit | server,
    }
    for k, v in sets.items():
        tot[k] |= v
    rows.append((m, sets))


def pct(s, t):
    return f"{100 * len(s) / len(t):.1f}%" if t else "-"


def table(title, data):
    print(f"## {title}\n")
    print("| Module | Lines | Own unit | All unit | Startup | Integration only | Cucumber only | Combined | Lines to reach 40% |")
    print("|---|---|---|---|---|---|---|---|---|")
    for name, s in data:
        t = s["all"]
        need = max(0, int(0.4 * len(t) + 0.999) - len(s["comb"]))
        print(f"| {name} | {len(t)} | {pct(s['own'], t)} | {pct(s['unit'], t)} | {pct(s['boot'], t)} | "
              f"{pct(s['itonly'], t)} | {pct(s['cuke'], t)} | {pct(s['comb'], t)} | {need} |")
    print()


rows.sort(key=lambda r: -len(r[1]["all"]))
table("Line coverage by module and suite", rows + [("**All modules**", tot)])

if len(sys.argv) > 2 and os.path.exists(sys.argv[2]):
    print("## Coverage data files\n")
    print("Every restart of the server starts a new JVM, so each file below is one server run.\n")
    print("| File | Bytes |\n|---|---|")
    for ln in open(sys.argv[2]):
        print("| " + " | ".join(ln.split()) + " |")
