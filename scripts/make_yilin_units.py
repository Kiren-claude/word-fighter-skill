#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把译林版 7 册词库转成「教材 → 单元」两级题库 + 七题型 wordlab。"""
import json
import re
from pathlib import Path

try:
    from lemminflect import getAllInflections
except Exception:  # 可选依赖：没有它时只信任已审计的 plural_ok
    getAllInflections = None

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ARENA = ROOT.parents[1] / "word-arena-skill" / "data" / "yilin-words.clean.json"
BASE = DATA / "wordlab_base.json"
OUT_UNITS = DATA / "units_yilin.json"
OUT_LAB = DATA / "wordlab_yilin.json"


def clean_form(x):
    s = str(x or "").strip().lower()
    return s if re.match(r"^[a-z][a-z'\-]*$", s) else ""


def main():
    raw = json.loads(ARENA.read_text(encoding="utf-8"))
    themes = raw["themes"]
    if len(themes) != 7:
        raise SystemExit(f"期望 7 册，实际 {len(themes)} 册")

    units = []
    all_words = []
    for ti, theme in enumerate(themes, 1):
        book = theme["name"]
        for li, lesson in enumerate(theme["lessons"], 1):
            items = []
            for w in lesson["words"]:
                en, cn = str(w.get("en", "")).strip(), str(w.get("cn", "")).strip()
                if en and cn:
                    items.append({"en": en, "cn": cn})
                    all_words.append(w)
            units.append({
                "id": f"y{ti}-u{li}",
                "name": lesson["name"],
                "subject": "英语",
                "kind": "en",
                "book": book,
                "fixed": True,
                "items": items,
            })
    OUT_UNITS.write_text(json.dumps(units, ensure_ascii=False, indent=1), encoding="utf-8")

    base = json.loads(BASE.read_text(encoding="utf-8")) if BASE.exists() else {}
    lab = {k: dict(v) for k, v in base.items()}
    for w in all_words:
        en = str(w.get("en", "")).strip().lower()
        if not en:
            continue
        cur = lab.get(en, {})
        infl = w.get("infl") or []
        types = [str(x.get("type", "")) for x in infl]
        forms = []
        pl = cur.get("pl")
        past = cur.get("past")
        pp = cur.get("pp")
        for x in infl:
            t, form = str(x.get("type", "")), clean_form(x.get("word"))
            if not form:
                continue
            if t == "复数":
                pl = pl or form
            elif t == "过去式":
                past = past or form
            elif t == "过去分词":
                pp = pp or form
            elif t in ("名词", "动词", "形容词", "副词"):
                forms.append([{"名词": "n", "动词": "v", "形容词": "adj", "副词": "adv"}[t], form])
        pos = cur.get("pos")
        if not pos:
            if any(t in ("动词", "过去式", "过去分词") for t in types):
                pos = "v"
            elif any(t in ("名词", "复数") for t in types):
                pos = "n"
            elif "形容词" in types:
                pos = "adj"
            elif "副词" in types:
                pos = "adv"
            else:
                pos = "n"
        wf = []
        for pair in (cur.get("wf") or []) + forms:
            if isinstance(pair, list) and len(pair) == 2:
                p, f = str(pair[0]), clean_form(pair[1])
                if p in ("n", "v", "adj", "adv") and f and f != en and [p, f] not in wf:
                    wf.append([p, f])
        # 复数门禁：只有名词复数（NNS）才写入 pl；responds 属于 VBZ，不是复数。
        plural_ok = cur.get("plural_ok")
        v3 = None
        if pl and plural_ok is None and getAllInflections is not None:
            try:
                infl = getAllInflections(en)
                plural_ok = pl in set(infl.get("NNS", ()))
                if pl in set(infl.get("VBZ", ())):
                    v3 = pl
            except Exception:
                plural_ok = None
        entry = {"pos": pos}
        if wf:
            entry["wf"] = wf
        if pl and plural_ok is True:
            entry["pl"] = pl
            entry["plural_ok"] = True
        elif pl:
            entry["plural_ok"] = False
            if v3:
                entry["v3"] = v3
        if past:
            entry["past"] = past
        if pp:
            entry["pp"] = pp
        if cur.get("cl"):
            entry["cl"] = cur["cl"]
        lab[en] = entry
    OUT_LAB.write_text(json.dumps(lab, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # 统计每单元可用题型
    def ready(unit, t):
        items = unit["items"]
        if t in ("en2cn", "cn2en"):
            return len(items)
        n = 0
        for it in items:
            w = lab.get(it["en"].lower())
            if not w:
                continue
            if t == "plural" and w.get("pl") and w.get("plural_ok") is True: n += 1
            if t == "past" and w.get("past"): n += 1
            if t == "pp" and w.get("pp"): n += 1
            if t == "cloze" and w.get("cl"): n += 1
            if t == "deriv":
                fam = [("", it["en"])] + [(x[0], x[1]) for x in (w.get("wf") or [])]
                if len({f for _, f in fam}) >= 4:
                    n += 1
        return n
    print(f"7 册 / {len(units)} 单元 / {sum(len(u['items']) for u in units)} 词 -> {OUT_UNITS}")
    print(f"wordlab {len(lab)} 条 -> {OUT_LAB}")
    for u in units:
        counts = {t: ready(u, t) for t in ("en2cn", "cn2en", "deriv", "plural", "past", "pp", "cloze")}
        types = sum(1 for v in counts.values() if v)
        print(f"  {u['book']:<10} {u['name']:<32} {len(u['items']):>3} 词 · {types} 题型 · {counts}")


if __name__ == "__main__":
    main()
