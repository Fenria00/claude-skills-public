# -*- coding: utf-8 -*-
"""
紫微斗數排盤+解讀 CLI / API
用法:
  python fortune.py --date 1995-8-16 --time 14:30 --gender 女 [--year 2026] [--format json|text]
輸出 JSON 結構(供網頁/APP 前端直接使用):
  { input, chart, overall, decades, yearly, advice, disclaimer, meta }
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ziwei_engine import (ZiweiChart, BRANCHES, STEMS, SIHUA, clock_to_hour_index,
                          brightness_of, decadal_sihua, yearly_info, xiaoxian_palace,
                          san_fang_si_zheng)

KB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "knowledge")
STARS = json.load(open(os.path.join(KB_DIR, "stars.json"), encoding="utf-8"))
KB = json.load(open(os.path.join(KB_DIR, "interpret_kb.json"), encoding="utf-8"))
STAR_PALACE = json.load(open(os.path.join(KB_DIR, "star_palace.json"), encoding="utf-8"))
GOODSET = ["左輔","右弼","文昌","文曲","天魁","天鉞","祿存"]
BADSET = ["火星","鈴星","擎羊","陀羅","地空","地劫"]

def cell_score(c, b):
    W = KB["score_weights"]; s = 0
    for m in c.minors.get(b, []):
        if m in GOODSET: s += W["benefic"]
        if m in BADSET: s += W["malefic"]
    for st in c.majors.get(b, []) + c.minors.get(b, []):
        if st in c.sihua: s += W["hua"][c.sihua[st]]
    for st in c.majors.get(b, []):
        t = brightness_of(st, BRANCHES[b])
        tierv = "廟旺" if t in ("廟","旺") else ("陷" if t == "陷" else "平")
        s += W["bright"][tierv]
    return s

def score_palace(c, b):
    W = KB["score_weights"]
    s = cell_score(c, b) * W["self_weight"]
    for rb in san_fang_si_zheng(b)[1:]:
        s += cell_score(c, rb) * W["trine_weight"]
    return s

def hua_hit_score(c, center_b, sihua_map):
    W = KB["score_weights"]; s = 0
    zone = san_fang_si_zheng(center_b)
    for h, star in sihua_map.items():
        if h not in "祿權科忌": continue
        for bb in range(12):
            if star in c.majors.get(bb, []) + c.minors.get(bb, []):
                if bb in zone: s += W["hua"][h]
                break
    return s

MAJORS14 = list(STARS["stars"].keys())

def bright_tier(b):
    if b in ("廟", "旺"): return "廟旺"
    if b in ("得", "利", "平", "不", ""): return "平"
    return "陷"

def star_line(star, branch, sihua_map):
    b = brightness_of(star, branch)
    parts = [f"{star}({b})" if b else star]
    if star in sihua_map:
        parts.append(f"化{sihua_map[star]}")
    return "".join(parts)

def build_chart_json(c: ZiweiChart):
    palaces = []
    for b in range(12):
        majors = c.majors.get(b, [])
        minors = c.minors.get(b, [])
        palaces.append({
            "branch": BRANCHES[b], "stem": c.palace_stems[b],
            "name": c.palace_name(b),
            "is_ming": b == c.ming, "is_shen": b == c.shen,
            "major_stars": [{"name": s, "brightness": brightness_of(s, BRANCHES[b]),
                             "hua": c.sihua.get(s)} for s in majors],
            "minor_stars": [{"name": s, "brightness": brightness_of(s, BRANCHES[b]),
                             "hua": c.sihua.get(s)} for s in minors],
            "misc_stars": c.misc.get(b, []),
            "decadal": {"start": c.decadal[b][0], "end": c.decadal[b][1]},
        })
    return {
        "lunar": f"{c.lunar_year}年{'閏' if c.is_leap else ''}{c.lunar_month}月{c.lunar_day}日{BRANCHES[c.hour]}時",
        "year_ganzhi": c.year_gz, "gender": c.gender,
        "five_element_ju": c.ju, "ming_branch": BRANCHES[c.ming], "shen_branch": BRANCHES[c.shen],
        "ming_zhu": c.ming_zhu, "shen_zhu": c.shen_zhu,
        "palaces": palaces,
    }

def interpret_palace(c, b, scope_sihua=None):
    """單宮論述:星曜本質 x 宮位領域 x 亮度 x 四化"""
    sihua_map = dict(c.sihua)
    if scope_sihua:
        sihua_map = {**sihua_map, **{v: k for k, v in scope_sihua.items() if k in "祿權科忌"}}
    majors = c.majors.get(b, [])
    minors = c.minors.get(b, [])
    pname = c.palace_name(b)
    pinfo = KB["palaces"][pname]
    texts = []
    # 空宮借對宮
    borrow = ""
    src_majors = majors
    if not majors:
        opp = (b + 6) % 12
        src_majors = c.majors.get(opp, [])
        borrow = "(本宮無主星,借對宮星曜參看,力量七成)"
    combo_key = "".join(sorted(src_majors, key=MAJORS14.index)) if len(src_majors) == 2 else None
    combo_key2 = "".join(sorted(src_majors, key=MAJORS14.index, reverse=True)) if len(src_majors) == 2 else None
    combo = STARS["combos"].get(combo_key) or STARS["combos"].get(combo_key2) if combo_key else None
    for s in src_majors:
        sp = STAR_PALACE.get(s, {}).get(pname, "")
        tier = bright_tier(brightness_of(s, BRANCHES[b]))
        mod = STARS["stars"][s]["brightness_mod"].get(tier, "")
        prefix = "星曜得地," if tier == "廟旺" else ("星曜落陷," if tier == "陷" else "")
        texts.append(f"{s}在{pname}:{sp}({prefix}{mod})。")
    if combo:
        texts.append(f"雙星組合:{combo}")
    # 四化
    for s in src_majors + minors:
        if s in c.sihua:
            hua = c.sihua[s]
            flavor = KB["sihua_star_flavor"].get(s, {}).get(hua, "")
            base = KB.get("sihua_in_palace", {}).get(hua, {}).get(pname) or KB["sihua"][hua]["in_palace"]
            texts.append(f"{s}化{hua}在{pname}:{base}" + (f"(星性:{flavor})" if flavor else "") + "。")
    # 吉煞
    goods = [m for m in minors if m in KB["benefics"]]
    bads = [m for m in minors if m in KB["malefics"]]
    if goods:
        texts.append("吉星:" + ";".join(f"{g}—{KB['benefics'][g]}" for g in goods) + "。")
    if bads:
        texts.append("煞星提點:" + ";".join(f"{m}—{KB['malefics'][m]}" for m in bads) + "。")
    misc = c.misc.get(b, [])
    if misc:
        MS = KB.get("misc_stars", {})
        groups = {}
        for s in misc:
            info = MS.get(s)
            if info: groups.setdefault(info["group"], []).append(s)
        lines = []
        for grp, ss in groups.items():
            descs = ";".join(f"{s}—{MS[s]['nature']}" for s in ss)
            lines.append(descs + f"({KB['misc_group_note'][grp]})" if len(ss) >= 2 else descs)
        texts.append("雜曜:" + " ".join(lines) + "。")
    trine = []
    for rb, lab in [((b+6)%12, "對宮"), ((b+4)%12, "三合"), ((b+8)%12, "三合")]:
        trine.append({"relation": lab, "palace": c.palace_name(rb), "branch": BRANCHES[rb],
                      "majors": c.majors.get(rb, []),
                      "hua_in": [f"{s}化{c.sihua[s]}" for s in c.majors.get(rb, []) + c.minors.get(rb, []) if s in c.sihua]})
    return {"palace": pname, "branch": BRANCHES[b], "domain": pinfo["domain"],
            "borrow_note": borrow, "reading": texts, "trine": trine,
            "score": score_palace(c, b)}

def detect_patterns(c):
    hits = []
    ming3 = san_fang_si_zheng(c.ming)
    stars3 = set(s for b in ming3 for s in c.majors.get(b, []))
    minors3 = set(s for b in ming3 for s in c.minors.get(b, []))
    mm = set(c.majors.get(c.ming, []))
    mn = set(c.minors.get(c.ming, []))
    if {"紫微", "天府"} <= mm: hits.append("紫府同宮")
    if {"天機", "太陰", "天同", "天梁"} <= stars3: hits.append("機月同梁")
    if {"七殺", "破軍", "貪狼"} <= stars3 and any(s in mm for s in ("七殺","破軍","貪狼")): hits.append("殺破狼")
    if {"太陽", "天梁"} <= stars3 and "文昌" in minors3 | mn and ("祿存" in minors3 | mn or "祿" in c.sihua.values() and any(c.sihua.get(s)=="祿" for s in stars3)):
        hits.append("陽梁昌祿")
    if {"太陽", "太陰"} <= stars3:
        if all(bright_tier(brightness_of(s, BRANCHES[b])) == "廟旺"
               for b in ming3 for s in c.majors.get(b, []) if s in ("太陽", "太陰")):
            hits.append("日月並明")
    lucun_tm = any({"祿存","天馬"} <= set(c.minors.get(b,[])) | set(c.minors.get((b+6)%12,[])) for b in range(12))
    if lucun_tm: hits.append("祿馬交馳")
    for b in range(12):
        if "貪狼" in c.majors.get(b, []) and ({"火星"} & set(c.minors.get(b, [])) or {"鈴星"} & set(c.minors.get(b, []))):
            hits.append("火貪/鈴貪"); break
    if "紫微" in mm and ({"左輔","右弼"} & mn or {"左輔"} <= set(c.minors.get((c.ming+1)%12,[])) | set(c.minors.get((c.ming-1)%12,[]))):
        hits.append("君臣慶會")
    return [p for p in KB["patterns"] if p["name"] in hits]

def build_advice(c):
    out = []
    ji_star = next(s for s, h in c.sihua.items() if h == "忌")
    ji_palace = None
    for b in range(12):
        if ji_star in c.majors.get(b, []) + c.minors.get(b, []):
            ji_palace = c.palace_name(b); break
    rules = {r["if"]: r["advice"] for r in KB["advice_rules"]}
    if ji_palace and f"忌入{ji_palace}" in rules:
        out.append({"reason": f"生年{ji_star}化忌入{ji_palace}宮", "advice": rules[f"忌入{ji_palace}"]})
    if f"{ji_star}化忌" in rules:
        out.append({"reason": f"{ji_star}化忌", "advice": rules[f"{ji_star}化忌"]})
    ming_sfsz = san_fang_si_zheng(c.ming)
    sha = [m for b in ming_sfsz for m in c.minors.get(b, []) if m in ("火星","鈴星","擎羊","陀羅")]
    if len(sha) >= 2:
        out.append({"reason": f"命宮三方四正會{('、'.join(sha))}", "advice": rules["火鈴羊陀會命"]})
    cai = next(b for b in range(12) if c.palace_name(b) == "財帛")
    if {"地空","地劫"} & set(m for b in san_fang_si_zheng(cai) for m in c.minors.get(b, [])):
        out.append({"reason": "空劫會照財帛", "advice": rules["空劫夾財帛或會財帛"]})
    return out

def build_decade(c, b):
    ds = decadal_sihua(c, b)
    start, end = c.decadal[b]
    themes = []
    for hua in "祿權科忌":
        star = ds[hua]
        loc = next((bb for bb in range(12) if star in c.majors.get(bb, []) + c.minors.get(bb, [])), None)
        if loc is not None:
            pn = c.palace_name(loc)
            flavor = KB["sihua_star_flavor"].get(star, {}).get(hua, KB["sihua"][hua]["meaning"])
            themes.append(f"限{hua}:{star}({pn})—{flavor}")
    focus = c.palace_name(b); focus_disp = focus if focus.endswith('宮') else focus + '宮'
    dec_score = score_palace(c, b) + hua_hit_score(c, b, {h: ds[h] for h in "祿權科忌"})
    return {"score": dec_score, "ages": f"{start}-{end}", "palace_branch": BRANCHES[b], "gong_gan": ds["干"],
            "base_palace": focus,
            "summary": f"{start}至{end}歲大限行{focus_disp}({c.palace_stems[b]}{BRANCHES[b]}),此十年人生重心與{KB['palaces'][focus]['domain']}相關議題交織。",
            "sihua_themes": themes}

def run(date, time_str, gender, target_year=None):
    pdate, hidx = clock_to_hour_index(date, time_str)
    c = ZiweiChart(pdate, hidx, gender)
    chart = build_chart_json(c)
    overall = {
        "ming_reading": interpret_palace(c, c.ming),
        "shen_note": f"身宮在{c.palace_name(c.shen)}宮:中年後(約35歲起)人生重心逐漸向{KB['palaces'][c.palace_name(c.shen)]['domain']}傾斜。",
        "ju_note": f"五行{['','','水二','木三','金四','土五','火六'][c.ju]}局,{c.ju}歲起大限。",
        "ming_zhu_shen_zhu": f"命主{c.ming_zhu}、身主{c.shen_zhu}。",
        "patterns": detect_patterns(c),
        "all_palaces": [interpret_palace(c, b) for b in range(12)],
    }
    order = sorted(range(12), key=lambda b: c.decadal[b][0])
    decades = [build_decade(c, b) for b in order]
    yearly = None
    if target_year:
        y = yearly_info(c, target_year)
        yb = BRANCHES.index(y["流年命宮"])
        nominal_age = target_year - (c.lunar_year) + 1
        xx = xiaoxian_palace(c, nominal_age) if nominal_age >= 1 else None
        cur_decade = next((b for b in range(12) if c.decadal[b][0] <= nominal_age <= c.decadal[b][1]), None)
        y_score = score_palace(c, yb) + hua_hit_score(c, yb, {k: v for k, v in y["四化"].items()})
        yearly = {
            "score": y_score,
            "year": target_year, "ganzhi": y["干支"], "nominal_age": nominal_age,
            "liunian_ming": {"branch": y["流年命宮"], "as_natal_palace": c.palace_name(yb)},
            "liunian_sihua": y["四化"],
            "xiaoxian": BRANCHES[xx] if xx is not None else None,
            "current_decade": f"{c.decadal[cur_decade][0]}-{c.decadal[cur_decade][1]}歲" if cur_decade is not None else None,
            "reading": interpret_palace(c, yb, scope_sihua=y["四化"]),
            "note": f"{target_year}{y['干支']}年,流年命宮坐本命{c.palace_name(yb)}宮,該宮星曜與流年四化({'、'.join(f'{v}化{k}' for k,v in y['四化'].items())})為本年主旋律。"
        }
    return {
        "input": {"solar_date": date, "time": time_str, "gender": gender,
                  "note_zi_hour": "23:00後出生已自動以隔日子時排盤" if time_str >= "23:00" else ""},
        "chart": chart, "overall": overall, "decades": decades, "yearly": yearly,
        "advice": build_advice(c),
        "disclaimer": KB["disclaimer"],
        "meta": {"school": STARS["_meta"]["school"], "engine_validation": "7700+組與iztro交叉驗證100%通過"},
    }

def to_text(r):
    L = []
    ch = r["chart"]
    L.append(f"◆ 基本盤:{ch['lunar']} {ch['year_ganzhi']}年 {ch['gender']}命")
    L.append(f"  命宮{ch['ming_branch']} 身宮{ch['shen_branch']} {r['overall']['ju_note']} {r['overall']['ming_zhu_shen_zhu']}")
    L.append("\n◆ 命宮總論")
    for t in r["overall"]["ming_reading"]["reading"]: L.append("  " + t)
    L.append("  " + r["overall"]["shen_note"])
    if r["overall"]["patterns"]:
        L.append("\n◆ 格局")
        for p in r["overall"]["patterns"]: L.append(f"  {p['name']}:{p['desc']}")
    L.append("\n◆ 十年大限")
    for d in r["decades"]:
        L.append(f"  {d['ages']}歲({d['gong_gan']}{d['palace_branch']}):{d['summary']}")
        for t in d["sihua_themes"]: L.append("    " + t)
    if r["yearly"]:
        yy = r["yearly"]
        L.append(f"\n◆ 流年 {yy['year']} {yy['ganzhi']}(虛歲{yy['nominal_age']},小限{yy['xiaoxian']}宮,大限{yy['current_decade']})")
        L.append("  " + yy["note"])
        for t in yy["reading"]["reading"]: L.append("  " + t)
    if r["advice"]:
        L.append("\n◆ 注意事項")
        for a in r["advice"]: L.append(f"  [{a['reason']}] {a['advice']}")
    L.append("\n" + r["disclaimer"])
    return "\n".join(L)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="國曆生日 YYYY-M-D")
    ap.add_argument("--time", required=True, help="出生時間 HH:MM(23:00後自動進隔日子時)")
    ap.add_argument("--gender", required=True, choices=["男", "女"])
    ap.add_argument("--year", type=int, help="查詢流年(西元)")
    ap.add_argument("--format", default="text", choices=["json", "text"])
    a = ap.parse_args()
    r = run(a.date, a.time, a.gender, a.year)
    if a.format == "json":
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print(to_text(r))
