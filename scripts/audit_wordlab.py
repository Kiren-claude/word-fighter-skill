#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit a WORDLAB block against open dictionaries.

Usage:
  python3 scripts/audit_wordlab.py --wordlab wordlab.json
  python3 scripts/audit_wordlab.py --html game.html --ecdict /path/to/ecdict.csv

The ECDICT CSV is optional but recommended. Download it from
https://github.com/skywind3000/ECDICT (ecdict.csv), then pass its path.
Exit code is 0 when no errors are found, 1 otherwise.
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter

POS = {"n", "v", "adj", "adv"}
POS_CN = {"n": "名词", "v": "动词", "adj": "形容词", "adv": "副词"}

# Keep this list in sync with BAD_DERIV in game.html.
BAD_DERIV = {
    ("usable", "n", "user"),
    ("realize", "adj", "real"),
    ("realize", "adv", "really"),
    ("analyst", "v", "analyze"),
    ("artwork", "adj", "artistic"),
    ("ashore", "n", "shore"),
    ("coating", "adj", "coated"),
    ("conservatory", "v", "conserve"),
    ("endangered", "n", "danger"),
    ("complex", "adv", "complexly"),
    ("responsibility", "v", "respond"),
    ("enable", "n", "ability"),
    ("international", "n", "nation"),
    ("realistic", "v", "realize"),
    ("reality", "v", "realize"),
    ("distinguished", "adj", "distinguishable"),
    ("tighten", "adv", "tightly"),
}


def load_wordlab(path):
    if path.endswith(".json"):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"const\s+WORDLAB\s*=\s*(\{.*?\})\s*;\s*(?:\n|$)", text, re.S)
    if not m:
        raise SystemExit("未在 HTML 中找到 const WORDLAB = {...};")
    return json.loads(m.group(1))


def load_ecdict(path):
    """Return (all_forms, headwords) from an ECDICT csv."""
    forms, heads = set(), set()
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            w = (row.get("word") or "").strip().lower()
            if not w:
                continue
            heads.add(w)
            forms.add(w)
            # exchange: p:plural/d:past/i:ing/3:third/s:plural/r:comparative/t:superlative
            for part in (row.get("exchange") or "").split("/"):
                if ":" in part:
                    for form in part.split(":", 1)[1].split(","):
                        form = form.strip().lower()
                        if form:
                            forms.add(form)
    return forms, heads


def is_single_word(s):
    return bool(re.fullmatch(r"[a-z][a-z'-]*", s or ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wordlab", help="wordlab.json")
    ap.add_argument("--html", help="HTML file containing const WORDLAB")
    ap.add_argument("--ecdict", help="ECDICT ecdict.csv (optional)")
    ap.add_argument("--max-print", type=int, default=80)
    args = ap.parse_args()
    if not args.wordlab and not args.html:
        ap.error("请提供 --wordlab 或 --html")

    lab = load_wordlab(args.wordlab or args.html)
    forms = heads = None
    if args.ecdict:
        if not os.path.exists(args.ecdict):
            raise SystemExit("ECDICT 文件不存在: " + args.ecdict)
        forms, heads = load_ecdict(args.ecdict)

    errors, warnings = [], []
    type_count = Counter()
    pair_count = 0
    for word, entry in sorted(lab.items()):
        w = word.strip().lower()
        if not is_single_word(w) and " " not in w:
            warnings.append(f"{word}: 词条包含非常规字符，已跳过严格校验")
        if not isinstance(entry, dict):
            errors.append(f"{word}: 词条不是对象")
            continue
        pos = entry.get("pos")
        type_count[pos] += 1
        if pos not in POS:
            errors.append(f"{word}: pos={pos!r} 不是 n/v/adj/adv")

        wf = entry.get("wf", [])
        if not isinstance(wf, list):
            errors.append(f"{word}: wf 不是数组")
            wf = []
        seen_targets = set()
        for pair in wf:
            if not isinstance(pair, list) or len(pair) != 2:
                errors.append(f"{word}: wf 项 {pair!r} 不是 [词性, 词]")
                continue
            p, d = pair[0], str(pair[1]).strip().lower()
            pair_count += 1
            if p not in POS:
                errors.append(f"{word}: 派生词性 {p!r} 非法")
                continue
            if p == pos:
                errors.append(f"{word}: 同词性派生 {p} -> {d}（应改为真正跨词性）")
            if d == w:
                errors.append(f"{word}: 派生词与词条相同")
            if d in seen_targets:
                warnings.append(f"{word}: 派生词 {d} 重复")
            seen_targets.add(d)
            if (w, p, d) in BAD_DERIV:
                errors.append(f"{word}: 命中语义黑名单 {p} -> {d}")
            if pos == "v" and w.endswith("en") and p == "adv" and d == w[:-2] + "ly":
                errors.append(f"{word}: 动词 -en 加 -ly 的假派生 -> {d}")
            if forms is not None and is_single_word(d) and d not in forms:
                errors.append(f"{word}: 派生词 {d} 未被 ECDICT 收录")

        pl = entry.get("pl")
        if pl is not None:
            pl = str(pl).strip().lower()
            if not pl:
                errors.append(f"{word}: pl 为空")
            elif forms is not None and is_single_word(pl) and pl not in forms:
                errors.append(f"{word}: 复数 {pl} 未被 ECDICT 收录")

        cl = entry.get("cl", [])
        if cl and not isinstance(cl, list):
            errors.append(f"{word}: cl 不是数组")
        elif cl:
            for item in cl:
                if not isinstance(item, list) or len(item) < 3:
                    errors.append(f"{word}: cl 项 {item!r} 不是 [句子, 答案, 提示词]")
                    continue
                ans = str(item[1]).strip().lower()
                if forms is not None and is_single_word(ans) and ans not in forms:
                    errors.append(f"{word}: 语法填空答案 {ans} 未被 ECDICT 收录")

        if forms is not None and is_single_word(w) and w not in forms:
            errors.append(f"{word}: 词条本身未被 ECDICT 收录")

    print("=" * 56)
    print(f"词条: {len(lab)}    派生对: {pair_count}    词性分布: {dict(type_count)}")
    if forms is not None:
        print(f"ECDICT: {len(heads)} 个词头 / {len(forms)} 个词形")
    else:
        print("ECDICT: 未提供（仅做结构、同词性、黑名单校验）")
    print("-" * 56)
    if errors:
        print(f"错误 {len(errors)} 条：")
        for e in errors[: args.max_print]:
            print("  ✗", e)
        if len(errors) > args.max_print:
            print(f"  ... 其余 {len(errors) - args.max_print} 条省略")
    if warnings:
        print(f"警告 {len(warnings)} 条：")
        for w in warnings[: args.max_print]:
            print("  !", w)
        if len(warnings) > args.max_print:
            print(f"  ... 其余 {len(warnings) - args.max_print} 条省略")
    if not errors:
        print("✓ 校验通过：没有发现结构性错误")
    print("=" * 56)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
