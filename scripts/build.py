#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单词拳皇 Word Fighter · 词表 → 单文件 HTML

用法：
    python3 scripts/build.py --words examples/wordlist.md --out 单词拳皇.html
    python3 scripts/build.py --words 词汇表.docx --title "单词拳皇 · 高一" \
        --subtitle "高一寒假讲义 · 双人同屏" --unit "Unit 1 校园生活" --out game.html

支持：.docx / .md / .markdown / .txt / .csv / .json
不依赖第三方库（docx 用标准库 zipfile 解包读取正文）。
"""

import argparse
import csv
import io
import json
import os
import re
import sys
import zipfile
from html import unescape

CJK = re.compile(r"[\u3400-\u9fff]")
EN_ONLY = re.compile(r"^[A-Za-z][A-Za-z\s'’.\-/()]*$")
HEADER_WORDS = {"word", "words", "english", "en", "单词", "英文", "词汇", "词条"}
POS_TAIL = re.compile(r"\s+(n|v|vt|vi|adj|adv|prep|conj|pron|num|art|int|phr|abbr)\.\s*$", re.I)
POS_ONLY = re.compile(r"^(n|v|vt|vi|adj|adv|prep|conj|pron|num|art|int|phr|abbr)\.?$", re.I)
POS_PAREN = re.compile(r"\s*\((?:n|v|vt|vi|adj|adv|prep|conj|pron|num|art|int|phr|abbr)\.?\)\s*$", re.I)


def clean_entry(en):
    """去掉英文末尾的词性标记：nervous adj. → nervous；take up phr. → take up"""
    s = POS_PAREN.sub("", en.strip())
    s = POS_TAIL.sub("", s)
    return s.strip()


def looks_sentence(en, cn):
    """判断一条是不是例句/句子，而不是单词或短语。"""
    s = en.strip()
    words = [w for w in s.split() if w]
    if re.search(r"[.?!;:]$", s) and not re.match(r"^(mr|mrs|ms|dr|etc)\.$", s, re.I):
        return True
    if re.search(r"[,;]", s):
        return True
    if len(words) > 5:
        return True
    if re.search(r"[。！？]", cn):
        return True
    if s[:1].isupper() and len(words) >= 3:
        return True
    return False


# ---------------------------------------------------------------- docx
def docx_text(path):
    """读取 .docx 正文，表格单元格用制表符分隔、表格行用换行分隔。"""
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = xml.replace("<w:tab/>", "\t").replace("<w:tab />", "\t")
    xml = re.sub(r"<w:br[^>]*/>", "\n", xml)
    xml = re.sub(r"</w:p>\s*(?=</w:tc>)", "", xml)
    xml = xml.replace("</w:tc>", "\t").replace("</w:tr>", "\n").replace("</w:p>", "\n")
    xml = re.sub(r"<[^>]+>", "", xml)
    return unescape(xml)


# ---------------------------------------------------------------- 行解析
def strip_md(s):
    s = s.replace("\ufeff", "")
    s = re.sub(r"`+", "", s)
    s = re.sub(r"\*\*|__|\*", "", s)
    s = re.sub(r"^#+\s*", "", s)
    s = re.sub(r"^[-*•·]\s+", "", s)
    s = re.sub(r"^\d+[.、)）]\s*", "", s)
    s = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", s)
    return s.strip()


def split_pair(line):
    s = strip_md(line)
    if not s:
        return None
    if re.match(r"^\|?[\s:：\-—]+\|", s):        # Markdown 表格分隔线
        return None
    if s.startswith("|"):
        s = s.strip("|")
    if "|" in s or "｜" in s:
        p = [strip_md(x) for x in re.split(r"[|｜]", s) if strip_md(x)]
        return p if len(p) >= 2 else None
    if "\t" in s:
        p = [x.strip() for x in s.split("\t") if x.strip()]
        return p if len(p) >= 2 else None
    m = re.match(r"^([A-Za-z][A-Za-z\s'’.\-/()]*?)\s*(?:[-—–:：=]\s*)?([\u3400-\u9fff].*)$", s)
    if m:
        return [m.group(1).strip(), m.group(2).strip()]
    if "," in s or "，" in s:
        p = [x.strip() for x in re.split(r"[,，]", s) if x.strip()]
        if len(p) >= 2:
            return p
    p = [x.strip() for x in re.split(r"\s{2,}|[-—–:：=]", s) if x.strip()]
    return p if len(p) >= 2 else None


def parse_text(text, keep_sentences=False, stats=None):
    words = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        p = split_pair(line)
        if not p:
            continue
        en = p[0]
        cn = "；".join(x for x in p[1:] if not POS_ONLY.match(x.strip()))
        if en.lower() in HEADER_WORDS or en.lower() == "word":
            continue
        en = clean_entry(en)
        if not EN_ONLY.match(en) or not CJK.search(cn):
            continue
        if not keep_sentences and looks_sentence(en, cn):
            if stats is not None:
                stats["skipped"] = stats.get("skipped", 0) + 1
            continue
        words.append({"en": en, "cn": cn})
    return words


def read_text(path):
    """读文本，UTF-8 失败自动回退 GB18030（Windows 记事本/Excel 导出的中文常见编码）。"""
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "ignore")


def parse_file(path, keep_sentences=False, stats=None):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return parse_text(docx_text(path), keep_sentences, stats)
    if ext in (".md", ".markdown", ".txt"):
        return parse_text(read_text(path), keep_sentences, stats)
    if ext == ".csv":
        out = []
        for row in csv.reader(io.StringIO(read_text(path))):
            row = [c.strip() for c in row if c and c.strip()]
            if len(row) >= 2 and EN_ONLY.match(row[0]) and CJK.search(row[1]):
                if row[0].lower() not in HEADER_WORDS:
                    out.append({"en": clean_entry(row[0]), "cn": "；".join(row[1:])})
        return out
    if ext == ".json":
        data = json.loads(read_text(path))
        arr = data if isinstance(data, list) else data.get("items", data.get("words", []))
        out = []
        for x in arr:
            en = x.get("en") or x.get("word")
            cn = x.get("cn") or x.get("meaning") or x.get("translation")
            if en and cn:
                out.append({"en": str(en).strip(), "cn": str(cn).strip()})
        return out
    raise SystemExit("不支持的文件类型：%s（支持 .docx/.md/.txt/.csv/.json）" % ext)


def dedupe(words):
    seen, out = set(), []
    for w in words:
        k = w["en"].strip().lower()
        if k and k not in seen:
            seen.add(k)
            out.append({"en": w["en"].strip(), "cn": w["cn"].strip()})
    return out


def js_json(obj):
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return s.replace("</", "<\\/")


def main():
    ap = argparse.ArgumentParser(description="单词拳皇 · 词表生成单文件 HTML")
    ap.add_argument("--words", nargs="+", help="词表文件，可多个")
    ap.add_argument("--units-json", "--data", dest="units_json", default=None, help="单元数组 JSON（多主题/整册），与 --words 二选一")
    ap.add_argument("--out", default="单词拳皇.html", help="输出 HTML 路径")
    ap.add_argument("--title", default="单词拳皇", help="浏览器标签标题")
    ap.add_argument("--subtitle", default="双人同屏 · 先答对者出招 · 连对攒满必杀", help="首页副标题")
    ap.add_argument("--unit", default="我的词表", help="题库单元名")
    ap.add_argument("--book", default="", help="题库/主题分组名")
    ap.add_argument("--template", default=None, help="自定义模板路径")
    ap.add_argument("--keep-sentences", action="store_true", help="保留疑似例句（默认自动跳过）")
    ap.add_argument("--dump-json", action="store_true", help="同时输出解析后的词表 JSON")
    ap.add_argument("--wordlab", default=None, help="拓展题型数据 JSON（词性转换/复数/语法填空，由 Agent 生成）")
    ap.add_argument("--hub", default=None, help="“返回基地”链接；本地整套应用可传 ./index.html")
    args = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    template_path = args.template or os.path.join(here, "..", "assets", "word-king.template.html")
    template = io.open(template_path, encoding="utf-8").read()

    words = []
    stats = {"skipped": 0}
    units = []
    if args.units_json:
        raw = json.load(io.open(args.units_json, encoding="utf-8"))
        if not isinstance(raw, list) or not raw:
            raise SystemExit("--units-json 必须是非空数组")
        for i, u in enumerate(raw):
            items = dedupe([{"en": str(x.get("en", "")).strip(), "cn": str(x.get("cn", "")).strip()}
                            for x in (u.get("items") or []) if x.get("en") and x.get("cn")])
            if not items:
                continue
            units.append({
                "id": u.get("id") or ("u%d" % (i + 1)),
                "name": u.get("name") or args.unit,
                "subject": u.get("subject") or "英语",
                "kind": u.get("kind") or "en",
                "book": u.get("book") or args.book or "",
                "items": items,
                "fixed": bool(u.get("fixed", True)),
            })
            if u.get("desc"):
                units[-1]["desc"] = str(u["desc"]).strip()
        if not units:
            raise SystemExit("--units-json 中没有有效词条")
        words = [x for u in units for x in u["items"]]
        print("  单元 JSON：%d 个单元 / %d 个词条" % (len(units), len(words)))
    else:
        if not args.words:
            raise SystemExit("需要 --words 或 --units-json")
        for p in args.words:
            got = parse_file(p, args.keep_sentences, stats)
            print("  %-40s %4d 条" % (os.path.basename(p), len(got)))
            words.extend(got)
        if stats["skipped"]:
            print("  已自动跳过 %d 条疑似例句/句子（要保留请加 --keep-sentences）" % stats["skipped"])
        words = dedupe(words)
        if not words:
            raise SystemExit("没有解析到有效词条。请检查文件格式（每行：英文 中文释义）。")
        units = [{
            "id": "u1",
            "name": args.unit,
            "subject": "英语",
            "kind": "en",
            "book": args.book,
            "items": words,
            "fixed": True,
        }]

    if args.wordlab:
        lab = json.load(io.open(args.wordlab, encoding="utf-8"))
        template = template.replace("const WORDLAB = {};", "const WORDLAB = " + js_json(lab) + ";", 1)
        print("  拓展题型数据：%d 个词条" % len(lab))

    html = (template
            .replace("__WORD_FIGHTER_UNITS__", js_json(units))
            .replace("__WORD_FIGHTER_TITLE__", args.title)
            .replace("__WORD_FIGHTER_SUBTITLE__", args.subtitle))
    if args.hub:
        html = html.replace("https://4mfh55wbxs1ku.doubao.link/app/app_17keann35e6", args.hub)

    with io.open(args.out, "w", encoding="utf-8") as f:
        f.write(html)

    size = os.path.getsize(args.out) / 1024.0 / 1024.0
    print("✅ %d 个词条 / %d 个单元 → %s（%.2f MB）" % (len(words), len(units), args.out, size))

    if args.dump_json:
        jp = os.path.splitext(args.out)[0] + ".json"
        with io.open(jp, "w", encoding="utf-8") as f:
            json.dump(words, f, ensure_ascii=False, indent=2)
        print("   词表 JSON：%s" % jp)


if __name__ == "__main__":
    main()
