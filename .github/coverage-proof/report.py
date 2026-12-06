#!/usr/bin/env python3
"""Line coverage per suite for one module, from JaCoCo XML reports.

usage: report.py unit.xml boot.xml cuke.xml > summary.md
  unit.xml  unit tests of the module
  boot.xml  server after startup, before any end-to-end test
  cuke.xml  server after the Cucumber end-to-end tests
"""
import sys
import xml.etree.ElementTree as ET


def lines(path):
    """Return (all_lines, covered_lines) as sets of (package, file, line)."""
    all_l, cov = set(), set()
    for pkg in ET.parse(path).getroot().iter("package"):
        for sf in pkg.iter("sourcefile"):
            for ln in sf.iter("line"):
                key = (pkg.get("name"), sf.get("name"), ln.get("nr"))
                all_l.add(key)
                if int(ln.get("ci")) > 0:
                    cov.add(key)
    return all_l, cov


total, unit = lines(sys.argv[1])
_, boot = lines(sys.argv[2])
_, server = lines(sys.argv[3])

cucumber_only = server - boot  # lines the end-to-end tests ran and startup did not
combined = unit | server


def row(name, s):
    return f"| {name} | {len(s)} | {100 * len(s) / len(total):.1f}% |"


print("## Coverage of fineract-charge by suite (line coverage)\n")
print(f"Lines in the module: **{len(total)}**\n")
print("| Suite | Lines covered | Coverage |\n|---|---|---|")
print(row("Unit tests", unit))
print(row("Server startup only", boot))
print(row("Server after Cucumber (includes startup)", server))
print(row("Cucumber only (startup excluded)", cucumber_only))
print(row("Combined (unit + server)", combined))
