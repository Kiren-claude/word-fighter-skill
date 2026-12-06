#!/usr/bin/env python3
"""Refresh the Word King template from the published AI build."""
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://4mfh55wbxs1ku.doubao.link/app/app_17k4d4bfquf"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "word-king.template.html"

html = urlopen(Request(URL, headers={"User-Agent": "word-fighter-skill-sync/1.0"}), timeout=180).read().decode("utf-8")
old = '  }else if(type==="过去式"||type==="过去分词"){\n    add(b+"ed");'
new = '  }else if(type==="过去式"||type==="过去分词"){\n    if(/e$/.test(b))add(b+"d");else add(b+"ed");'
if html.count(old) != 1:
    raise SystemExit(f"wrong-form marker count={html.count(old)}")
html = html.replace(old, new, 1)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
