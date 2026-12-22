#!/usr/bin/env python3
"""Print Artificial Analysis scores per effort level as a Markdown table.

Usage: aa_scores.py claude-opus-5-6 gpt-6-3-astra ...   (AA model page slugs)
Needs the firecrawl CLI. One scrape per slug.
"""
import json, re, subprocess, sys

def efforts(slug):
    r = subprocess.run(["firecrawl", "scrape", f"https://artificialanalysis.ai/models/{slug}", "-f", "rawHtml"],
                       capture_output=True, text=True, check=True)
    html = r.stdout.replace('\\"', '"').replace("\\\\", "\\")
    dec, best = json.JSONDecoder(), {}
    for m in re.finditer(r'\{"id":"[^"]+",[^{}]{0,200}?"slug":"(' + re.escape(slug) + r'[^"]*)"', html):
        try:
            o, _ = dec.raw_decode(html[m.start():])
        except ValueError:
            continue
        # The page repeats each model in short form; the longest object has the scores.
        if len(str(o)) > len(str(best.get(m[1], ""))):
            best[m[1]] = o
    return best

def get(o, *path):
    for p in path:
        o = (o or {}).get(p)
    return o

def fmt(x, n=0, mul=1):
    return "-" if x is None else f"{x * mul:.{n}f}"

print("| slug | index | $/task | min/task | TB41 | FrontierCode | TB-Science | Briefcase | Halluc. |")
print("|---|---|---|---|---|---|---|---|---|")
for slug in sys.argv[1:]:
    rows = [(s, o) for s, o in efforts(slug).items() if get(o, "intelligenceIndex") is not None]
    if not rows:
        print(f"{slug}: no scores on the page", file=sys.stderr)
    for s, o in sorted(rows, key=lambda r: -r[1]["intelligenceIndex"]):
        print("|", " | ".join([s, fmt(o["intelligenceIndex"]),
              fmt(get(o, "intelligenceIndexCostPerTask", "cost", "total"), 2),
              fmt(get(o, "intelligenceIndexTimePerTask"), 1, 1 / 60),
              fmt(get(o, "terminalBench41"), 0, 100), fmt(get(o, "frontiercode20"), 0, 100),
              fmt(get(o, "terminalBenchScience"), 0, 100), fmt(get(o, "briefcaseBreakdown", "overall", "elo")),
              fmt(get(o, "omniscienceHallucinationRate"), 0, 100)]), "|")
