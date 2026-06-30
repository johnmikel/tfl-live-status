#!/usr/bin/env python3
"""Inline the TfL snapshot into a self-contained index.html.
   Refresh snapshot:  curl '.../Line/Mode/tube,dlr,overground,elizabeth-line,tram/Status' -> data/tfl-snapshot.json
   Then:              python3 build.py
   (The page also fetches the TfL Unified API live in-browser; the snapshot is the fallback.)"""
import json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
data = open(os.path.join(ROOT, "data", "tfl-snapshot.json")).read().strip()
tpl = open(os.path.join(ROOT, "index.template.html")).read()
open(os.path.join(ROOT, "index.html"), "w").write(tpl.replace("__DATA__", data))
print("built index.html — %d lines in snapshot" % len(json.loads(data)["lines"]))
