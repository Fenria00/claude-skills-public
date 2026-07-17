# -*- coding: utf-8 -*-
"""交叉驗證:自製引擎 vs py-iztro(= iztro,線上排盤網站 ziwei.pub 等使用的引擎)
比對項目:農曆轉換/命身宮/宮干/五行局/十四主星/輔星煞星/生年四化/大限歲數
"""
import random, sys
from py_iztro import Astro
from ziwei_engine import ZiweiChart, BRANCHES, STEMS

# 簡繁對照(iztro 輸出為簡體)
S2T = {"命宫":"命宮","兄弟":"兄弟","夫妻":"夫妻","子女":"子女","财帛":"財帛","疾厄":"疾厄",
       "迁移":"遷移","仆役":"僕役","官禄":"官祿","田宅":"田宅","福德":"福德","父母":"父母",
       "紫微":"紫微","天机":"天機","太阳":"太陽","武曲":"武曲","天同":"天同","廉贞":"廉貞",
       "天府":"天府","太阴":"太陰","贪狼":"貪狼","巨门":"巨門","天相":"天相","天梁":"天梁",
       "七杀":"七殺","破军":"破軍","文昌":"文昌","文曲":"文曲","左辅":"左輔","右弼":"右弼",
       "天魁":"天魁","天钺":"天鉞","禄存":"祿存","擎羊":"擎羊","陀罗":"陀羅","火星":"火星",
       "铃星":"鈴星","地空":"地空","地劫":"地劫","天马":"天馬",
       "禄":"祿","权":"權","科":"科","忌":"忌"}
def t(s): return S2T.get(s, s)

MINOR_SET = {"文昌","文曲","左輔","右弼","天魁","天鉞","祿存","擎羊","陀羅","火星","鈴星","地空","地劫","天馬"}

astro = Astro()

def compare_one(date, hour, gender, verbose=False):
    errs = []
    mine = ZiweiChart(date, hour, gender)
    ref = astro.by_solar(date, hour, gender)
    # 建 iztro 索引: branch -> palace
    ref_by_branch = {p.earthly_branch: p for p in ref.palaces}
    ref_by_branch = {t(k): v for k, v in ref_by_branch.items()}
    # 五行局
    ju_map = {"水二局":2,"木三局":3,"金四局":4,"土五局":5,"火六局":6}
    ref_ju = ju_map[ref.five_elements_class.replace("水二局","水二局")] if ref.five_elements_class in ju_map else None
    if ref_ju is None:
        for k,v in ju_map.items():
            if any(c in ref.five_elements_class for c in k): ref_ju = v
    if mine.ju != ref_ju:
        errs.append(f"五行局: mine={mine.ju} ref={ref.five_elements_class}")
    for b in range(12):
        br = BRANCHES[b]
        rp = ref_by_branch[br]
        # 宮名(命宮位置)
        if t(rp.name) != mine.palace_name(b):
            errs.append(f"{br}宮名: mine={mine.palace_name(b)} ref={t(rp.name)}")
        # 宮干
        if rp.heavenly_stem != mine.palace_stems[b]:
            errs.append(f"{br}宮干: mine={mine.palace_stems[b]} ref={rp.heavenly_stem}")
        # 身宮
        if rp.is_body_palace != (b == mine.shen):
            errs.append(f"{br}身宮標記不符")
        # 主星
        ref_majors = sorted(t(s.name) for s in rp.major_stars)
        my_majors = sorted(mine.majors.get(b, []))
        if ref_majors != my_majors:
            errs.append(f"{br}主星: mine={my_majors} ref={ref_majors}")
        # 輔星(只比對本引擎實作的 14 顆)
        ref_minors = sorted(t(s.name) for s in rp.minor_stars if t(s.name) in MINOR_SET)
        # iztro 把祿存/天馬/火鈴/空劫放 minor 或 adjective? 檢查 adjective too
        ref_minors += sorted(t(s.name) for s in rp.adjective_stars if t(s.name) in MINOR_SET)
        ref_minors = sorted(ref_minors)
        my_minors = sorted(mine.minors.get(b, []))
        if ref_minors != my_minors:
            errs.append(f"{br}輔星: mine={my_minors} ref={ref_minors}")
        # 四化(生年,掛在星上)
        for s in list(rp.major_stars) + list(rp.minor_stars):
            if s.mutagen:
                star, hua = t(s.name), t(s.mutagen)
                if mine.sihua.get(star) != hua:
                    errs.append(f"四化: ref {star}化{hua}, mine={mine.sihua.get(star)}")
        # 大限
        if tuple(rp.decadal.range) != mine.decadal[b]:
            errs.append(f"{br}大限: mine={mine.decadal[b]} ref={rp.decadal.range}")
    # 我方四化在 ref 中都存在
    return errs, mine

def main(n=300, seed=42):
    random.seed(seed)
    fail = 0; leap_skipped = 0; tested = 0
    fail_cases = []
    for i in range(n):
        y = random.randint(1940, 2025)
        mth = random.randint(1, 12)
        day = random.randint(1, 28)
        hour = random.randint(0, 11)   # 0=早子時
        gender = random.choice(["男", "女"])
        date = f"{y}-{mth}-{day}"
        try:
            mine = ZiweiChart(date, hour, gender)
            if mine.is_leap:
                leap_skipped += 1
                continue  # 閏月各派處理不同,另行專項測試
            errs, _ = compare_one(date, hour, gender)
            tested += 1
            if errs:
                fail += 1
                fail_cases.append((date, hour, gender, errs[:6]))
        except Exception as e:
            fail += 1
            fail_cases.append((date, hour, gender, [f"EXCEPTION: {e}"]))
    print(f"隨機測試 {tested} 組(另跳過閏月 {leap_skipped} 組)")
    print(f"通過: {tested - fail}  失敗: {fail}  通過率: {(tested-fail)/max(tested,1)*100:.1f}%")
    for c in fail_cases[:10]:
        print("FAIL:", c[0], BRANCHES[c[1]]+"時", c[2])
        for e in c[3]: print("   ", e)

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    main(n)
