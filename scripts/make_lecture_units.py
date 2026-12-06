#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把高一/高二寒假讲义 docx 拆成「主题 → 课时」两级题库。

源文件结构：每册 12 个 Unit，每个 Unit 的 PART 1 WORD BANK 有 25 个词，
Useful Expressions 另有 3–5 条短语。输出给单词拳皇的 units JSON：
book = 主题名，name = Unit N · 语法点，desc = 阅读话题。
"""
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

BOOKS = {
    "h1": {
        "doc": Path("/Users/kiren./Desktop/补习班/高中/寒假2026/高一/高一寒假讲义_12天全本.docx"),
        "pool": DATA / "theme_pool_h1.json",
        "out": DATA / "units_h1.json",
        "themes": {
            1: "主题一 · 校园与成长",
            2: "主题二 · 科技与人工智能",
            3: "主题三 · 文化与家乡",
            4: "主题四 · 自然与生态生活",
        },
        "ranges": {1: [1, 2, 3], 2: [4, 5, 6], 3: [7, 8, 9, 10], 4: [11, 12]},
    },
    "h2": {
        "doc": Path("/Users/kiren./Desktop/补习班/高中/寒假2026/高二/高二寒假讲义_12天全本.docx"),
        "pool": DATA / "theme_pool_h2.json",
        "out": DATA / "units_h2.json",
        "themes": {
            1: "主题一 · 校园与成长",
            2: "主题二 · 科技与人工智能",
            3: "主题三 · 文化与家乡",
            4: "主题四 · 自然与生态生活",
        },
        "ranges": {1: [1, 2, 3], 2: [4, 5, 6, 7], 3: [8, 9, 10, 11], 4: [12]},
    },
}


def norm(s):
    s = re.sub(r"[’‘]", "'", str(s or "")).strip().lower()
    s = re.sub(r"…+|\.{3,}", " ", s)
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def iter_blocks(doc):
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)


def parse_doc(path):
    doc = Document(str(path))
    blocks = list(iter_blocks(doc))

    # 目录行：Unit 1 ... ｜ 阅读话题
    toc = {}
    for b in blocks:
        if isinstance(b, Paragraph):
            t = b.text.strip()
            m = re.match(r"^Unit\s+(\d+)\s+(.+?)｜\s*(.+)$", t)
            if m:
                toc[m.group(1)] = (m.group(2).strip(), m.group(3).strip())

    units = []
    cur = None
    after_wordbank = False
    useful = False

    for b in blocks:
        if isinstance(b, Paragraph):
            t = b.text.strip()
            if not t:
                continue
            m = re.match(r"^Unit\s+(\d+)\s{2,}(.+)$", t)
            if m and "｜" not in t:
                num = m.group(1)
                grammar = re.split(r"\t", m.group(2))[0].strip()
                grammar = re.sub(r"\s+", " ", grammar)
                reading = toc.get(num, ("", ""))[1]
                desc = re.split(r"\s{2,}|(?<=[\u4e00-\u9fff])\s+(?=[A-Z])", reading)[0].strip(" ｜")
                cur = {
                    "num": int(num),
                    "name": f"Unit {num} · {grammar}",
                    "desc": desc,
                    "items": [],
                    "seen": set(),
                }
                units.append(cur)
                after_wordbank = False
                useful = False
                continue
            if t.startswith("PART 1") and "WORD BANK" in t:
                after_wordbank = True
                useful = False
                continue
            if t.startswith("Useful Expressions"):
                useful = True
                continue
            if useful:
                if t.startswith("PART 2") or t.startswith("Useful sentences"):
                    useful = False
                    continue
                parts = [x.strip() for x in re.split(r"\s{2,}", t) if x.strip()]
                if len(parts) >= 2 and cur:
                    en, cn = parts[0], parts[1]
                    if re.match(r"^[A-Za-z][A-Za-z\s'’.\-/()]*$", en) and re.search(r"[\u4e00-\u9fff]", cn):
                        k = norm(en)
                        if k and k not in cur["seen"]:
                            cur["seen"].add(k)
                            cur["items"].append({"en": en, "cn": cn})
        else:
            rows = b.rows
            if after_wordbank and cur and rows and rows[0].cells:
                if rows[0].cells[0].text.strip().lower().startswith("no"):
                    for r in rows[1:]:
                        cells = [c.text.strip() for c in r.cells]
                        if len(cells) >= 5 and re.match(r"^\d+$", cells[0]):
                            en, cn = cells[1], cells[4]
                            if en and cn:
                                k = norm(en)
                                if k and k not in cur["seen"]:
                                    cur["seen"].add(k)
                                    cur["items"].append({"en": en, "cn": cn})
                    after_wordbank = False

    # 同一 Unit 可能在页眉/正文重复出现；按编号合并，保留第一次的标题
    merged = {}
    for u in units:
        n = u["num"]
        if n not in merged:
            merged[n] = {"num": n, "name": u["name"], "desc": u["desc"], "items": [], "seen": set()}
        for x in u["items"]:
            k = norm(x["en"])
            if k and k not in merged[n]["seen"]:
                merged[n]["seen"].add(k)
                merged[n]["items"].append(x)
    for u in merged.values():
        u.pop("seen", None)
    return [merged[k] for k in sorted(merged)]


def merge_pool(units, pool_path, ranges):
    """把现有主题题库中解析漏掉的短语补回对应主题的第一课时，保证主题混合完整。"""
    if not pool_path.exists():
        return
    pool = json.loads(pool_path.read_text(encoding="utf-8"))
    num_to_theme = {n: t for t, nums in ranges.items() for n in nums}
    for n, u in enumerate(units, 1):
        u["theme"] = num_to_theme[u["num"]]
    for theme, nums in ranges.items():
        theme_units = [u for u in units if u["num"] in nums]
        if not theme_units:
            continue
        have = {norm(x["en"]) for u in theme_units for x in u["items"]}
        pool_unit = next((x for x in pool if x.get("name", "").startswith(f"主题{'一二三四'[theme-1]}")), None)
        if not pool_unit:
            continue
        for x in pool_unit.get("items", []):
            k = norm(x.get("en", ""))
            if k and k not in have:
                theme_units[0]["items"].append({"en": x["en"], "cn": x["cn"]})
                have.add(k)


def build(level):
    cfg = BOOKS[level]
    units = parse_doc(cfg["doc"])
    merge_pool(units, cfg["pool"], cfg["ranges"])
    out = []
    for u in units:
        theme = next((t for t, nums in cfg["ranges"].items() if u["num"] in nums), 1)
        out.append({
            "id": f"{level}-t{theme}-u{u['num']}",
            "name": u["name"],
            "desc": u["desc"],
            "subject": "英语",
            "kind": "en",
            "book": cfg["themes"][theme],
            "fixed": True,
            "items": u["items"],
        })
    cfg["out"].write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{level}: {len(out)} 个课时 / {sum(len(u['items']) for u in out)} 个词条 -> {cfg['out']}")
    for u in out:
        print(f"  {u['book']} | {u['name']} | {len(u['items'])} 条")


if __name__ == "__main__":
    for lv in (sys.argv[1:] or ["h1", "h2"]):
        build(lv)
