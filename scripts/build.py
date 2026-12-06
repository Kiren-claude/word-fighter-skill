#!/usr/bin/env python3
"""Build a single-file 单词拳皇 (Word King) HTML from a vocabulary JSON.

The template already contains the full game (UI, sprites, audio, AI question
module). This script only replaces the two embedded data constants and
optionally the page title / hub link. No third-party dependencies.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

TYPE_TO_CODE = {
    "名词": "n", "n": "n", "noun": "n",
    "动词": "v", "v": "v", "verb": "v",
    "形容词": "adj", "adj": "adj", "adjective": "adj",
    "副词": "adv", "adv": "adv", "adverb": "adv",
    "复数": "pl", "pl": "pl", "plural": "pl",
    "过去式": "past", "past": "past",
    "过去分词": "pp", "pp": "pp",
}
DERIV_CODES = {"n", "v", "adj", "adv"}


def die(msg: str) -> "NoReturn":
    print(f"error: {msg}", file=sys.stderr)
    raise SystemExit(1)


def norm_pos(value: Any) -> str:
    if not value:
        return ""
    text = str(value).strip()
    return TYPE_TO_CODE.get(text.lower()) or TYPE_TO_CODE.get(text) or ""


def clean_text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def clean_word(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    en = clean_text(raw.get("en") or raw.get("word"))
    cn = clean_text(raw.get("cn") or raw.get("meaning") or raw.get("translation"))
    if not en or not cn or not re.match(r"^[A-Za-z]", en):
        return None
    infl: list[dict[str, str]] = []
    for item in raw.get("infl") or raw.get("inflections") or []:
        if isinstance(item, dict):
            t = norm_pos(item.get("type"))
            w = clean_text(item.get("word"))
            if t and w:
                infl.append({"type": t, "word": w})
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            t = norm_pos(item[0])
            w = clean_text(item[1])
            if t and w:
                infl.append({"type": t, "word": w})
    cl: list[list[str]] = []
    for item in raw.get("cl") or raw.get("cloze") or []:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            sentence = clean_text(item[0])
            answer = clean_text(item[1])
            prompt = clean_text(item[2]) if len(item) > 2 else en
            if sentence and "___" in sentence and answer:
                cl.append([sentence, answer, prompt])
        elif isinstance(item, dict):
            sentence = clean_text(item.get("sentence") or item.get("q"))
            answer = clean_text(item.get("answer") or item.get("a"))
            prompt = clean_text(item.get("prompt") or item.get("hint") or en)
            if sentence and "___" in sentence and answer:
                cl.append([sentence, answer, prompt])
    return {"en": en, "cn": cn, "pos": norm_pos(raw.get("pos")), "infl": infl, "cl": cl}


def normalize_data(raw: Any) -> tuple[list[dict[str, Any]], list[str]]:
    warnings: list[str] = []
    if isinstance(raw, list):
        words = [w for w in (clean_word(x) for x in raw) if w]
        if not words:
            die("no valid words after cleaning")
        return [{"name": "我的词表", "lessons": [{"name": "Unit 1", "words": words}]}], warnings
    if not isinstance(raw, dict):
        die("data must be a JSON object with themes[] or a flat array")
    themes = raw.get("themes")
    if not isinstance(themes, list) or not themes:
        die("themes[] is empty")
    out: list[dict[str, Any]] = []
    for theme in themes:
        if not isinstance(theme, dict):
            continue
        lessons = theme.get("lessons")
        if not isinstance(lessons, list):
            continue
        tname = clean_text(theme.get("name")) or f"主题 {len(out) + 1}"
        out_lessons = []
        for lesson in lessons:
            if not isinstance(lesson, dict):
                continue
            lname = clean_text(lesson.get("name")) or f"Unit {len(out_lessons) + 1}"
            words = [w for w in (clean_word(x) for x in (lesson.get("words") or [])) if w]
            if not words:
                warnings.append(f"{tname} / {lname}: 没有有效词条，已跳过")
                continue
            out_lessons.append({"name": lname, "words": words})
        if out_lessons:
            out.append({"name": tname, "lessons": out_lessons})
    if not out:
        die("no valid theme/lesson after cleaning")
    return out, warnings


def merge_wordlab(lab: dict[str, dict[str, Any]], word: dict[str, Any]) -> None:
    key = word["en"].lower()
    entry = lab.setdefault(key, {"pos": "", "wf": [], "past": "", "pp": "", "pl": "", "cl": [], "pos_all": [], "plural_ok": False, "plural_q_ok": False, "verb_ok": False})
    if word["pos"] and not entry["pos"]:
        entry["pos"] = word["pos"]
    for item in word["infl"]:
        t, w = item["type"], item["word"]
        if t in DERIV_CODES:
            pair = [t, w]
            if pair not in entry["wf"]:
                entry["wf"].append(pair)
            if t not in entry["pos_all"]:
                entry["pos_all"].append(t)
        elif t == "pl":
            entry["pl"] = entry["pl"] or w
        elif t == "past":
            entry["past"] = entry["past"] or w
        elif t == "pp":
            entry["pp"] = entry["pp"] or w
    for row in word["cl"]:
        if row not in entry["cl"]:
            entry["cl"].append(row)
    entry["plural_ok"] = bool(entry["pl"])
    entry["plural_q_ok"] = bool(entry["pl"])
    entry["verb_ok"] = bool(entry["past"] or entry["pp"])
    if entry["pos"] and entry["pos"] not in entry["pos_all"]:
        entry["pos_all"].insert(0, entry["pos"])


def build(data: Any, template: str, title: str, hub: str) -> tuple[str, dict[str, int]]:
    themes, warnings = normalize_data(data)
    units: list[dict[str, Any]] = []
    lab: dict[str, dict[str, Any]] = {}
    word_count = 0
    for ti, theme in enumerate(themes, 1):
        for li, lesson in enumerate(theme["lessons"], 1):
            unit = {"id": f"b{ti}-u{li}", "name": lesson["name"], "subject": "英语", "kind": "en", "book": theme["name"], "items": [], "fixed": True}
            for word in lesson["words"]:
                unit["items"].append({"en": word["en"], "cn": word["cn"]})
                merge_wordlab(lab, word)
                word_count += 1
            units.append(unit)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    lab_json = json.dumps(lab, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    units_json = json.dumps(units, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    out = re.sub(r"^const WORDLAB = .*;$", "const WORDLAB = " + lab_json + ";", template, count=1, flags=re.M)
    out = re.sub(r"^const BUILTINS = .*;$", "const BUILTINS = " + units_json + ";", out, count=1, flags=re.M)
    if "const WORDLAB =" not in out or "const BUILTINS =" not in out:
        die("template does not contain const WORDLAB / const BUILTINS lines")
    if title:
        safe_title = html.escape(title, quote=False)
        out = re.sub(r"<title>.*?</title>", f"<title>{safe_title}</title>", out, count=1, flags=re.S)
    if hub:
        out = out.replace("./译林版整合.html", hub)
        out = out.replace("https://4mfh55wbxs1ku.doubao.link/app/app_17keann35e6", hub)
    out = re.sub(r'<base\s+href="[^"]*">', '<base href="./">', out, count=1)
    stats = {"themes": len(themes), "units": len(units), "words": word_count, "wordlab": len(lab), "with_plural": sum(1 for v in lab.values() if v["plural_ok"]), "with_past": sum(1 for v in lab.values() if v["past"]), "with_cloze": sum(1 for v in lab.values() if v["cl"])}
    return out, stats


def main() -> None:
    here = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description="Build 单词拳皇 single-file HTML from a word list")
    ap.add_argument("--data", required=True, help="词表 JSON（themes[] 或扁平数组）")
    ap.add_argument("--out", default="单词拳皇.html", help="输出 HTML 路径")
    ap.add_argument("--template", default=str(here / "assets" / "word-king.template.html"), help="模板 HTML")
    ap.add_argument("--title", default="单词拳皇 · WORD KING", help="浏览器标题")
    ap.add_argument("--hub", default="https://4mfh55wbxs1ku.doubao.link/app/app_17keann35e6", help="“返回基地”链接；本地整套应用可传 ./译林版整合.html")
    args = ap.parse_args()
    data_path = Path(args.data)
    template_path = Path(args.template)
    if not data_path.is_file():
        die(f"data not found: {data_path}")
    if not template_path.is_file():
        die(f"template not found: {template_path}")
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        die(f"invalid JSON: {e}")
    template = template_path.read_text(encoding="utf-8")
    out, stats = build(data, template, args.title, args.hub)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out, encoding="utf-8")
    print(f"built {out_path} | themes={stats['themes']} units={stats['units']} words={stats['words']} wordlab={stats['wordlab']} plural={stats['with_plural']} past={stats['with_past']} cloze={stats['with_cloze']}")


if __name__ == "__main__":
    main()
