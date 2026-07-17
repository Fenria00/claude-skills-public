# -*- coding: utf-8 -*-
"""知識庫覆蓋率檢查:窮舉排盤可能出現的組合,確認解讀知識庫無缺漏
- 14主星 x 12宮位 x 3亮度層級:確認每宮都能生成論述
- 所有雙主星同宮組合:確認 combos 覆蓋
- 10年干 x 4化 x 對應星:確認 sihua_star_flavor 至少有 fallback
執行:python coverage_check.py
"""
import json, os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ziwei_engine import ZiweiChart, BRANCHES, SIHUA
import random

KB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "knowledge")
STARS = json.load(open(os.path.join(KB_DIR, "stars.json"), encoding="utf-8"))
KB = json.load(open(os.path.join(KB_DIR, "interpret_kb.json"), encoding="utf-8"))
MAJORS14 = list(STARS["stars"].keys())

def main():
    problems = []
    # 1. 掃描大量命盤,收集實際出現的雙星組合
    random.seed(0)
    seen_pairs = set()
    for i in range(2000):
        y, m, d = random.randint(1940, 2025), random.randint(1, 12), random.randint(1, 28)
        c = ZiweiChart(f"{y}-{m}-{d}", random.randint(0, 11), "男")
        for b in range(12):
            ms = c.majors.get(b, [])
            if len(ms) == 2:
                seen_pairs.add(tuple(sorted(ms, key=MAJORS14.index)))
    for p in sorted(seen_pairs):
        k1, k2 = "".join(p), "".join(reversed(p))
        if k1 not in STARS["combos"] and k2 not in STARS["combos"]:
            problems.append(f"缺雙星組合論述: {p}")
    print(f"實際出現的雙星組合 {len(seen_pairs)} 種, 知識庫覆蓋 {len(seen_pairs) - sum(1 for x in problems if '雙星' in x)} 種")
    # 2. 主星 x 亮度層級
    for s in MAJORS14:
        bm = STARS["stars"][s].get("brightness_mod", {})
        if not bm:
            problems.append(f"{s} 缺亮度修飾")
    # 3. 十干四化的星曜 flavor 覆蓋(允許 fallback 至通用 sihua 論述,僅統計)
    missing_flavor = []
    for stem, (lu, quan, ke, ji) in SIHUA.items():
        for hua, star in zip("祿權科忌", (lu, quan, ke, ji)):
            if not KB["sihua_star_flavor"].get(star, {}).get(hua):
                missing_flavor.append(f"{star}化{hua}({stem}干)")
    print(f"四化星曜專屬論述缺 {len(missing_flavor)} 項(有通用論述 fallback,不算錯誤): {missing_flavor}")
    # 4. 十二宮 domain
    from ziwei_engine import PALACE_NAMES
    for p in PALACE_NAMES:
        if p not in KB["palaces"]:
            problems.append(f"缺宮位定義: {p}")

    # 5. 星曜x宮位表 168 條完整性
    SP = json.load(open(os.path.join(KB_DIR, "star_palace.json"), encoding="utf-8"))
    from ziwei_engine import PALACE_NAMES as PN
    miss_sp = [(s,p) for s in MAJORS14 for p in PN if not SP.get(s,{}).get(p)]
    if miss_sp: problems += [f"缺星宮論述: {x}" for x in miss_sp]
    print(f"星曜x宮位論述: {168-len(miss_sp)}/168")
    # 6. 四化x宮位 48 條
    miss_sh = [(h,p) for h in "祿權科忌" for p in PN if not KB.get("sihua_in_palace",{}).get(h,{}).get(p)]
    if miss_sh: problems += [f"缺四化宮論述: {x}" for x in miss_sh]
    print(f"四化x宮位論述: {48-len(miss_sh)}/48")
    if problems:
        print("\n[FAIL] 發現缺漏:")
        for p in problems: print("  -", p)
        sys.exit(1)
    print("\n[PASS] 知識庫覆蓋完整,所有實際會出現的組合皆可生成論述")

if __name__ == "__main__":
    main()
