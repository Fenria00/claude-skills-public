# -*- coding: utf-8 -*-
"""
紫微斗數排盤引擎(獨立實作,依《紫微斗數全書》通行安星訣)
用途:與 py-iztro(iztro 引擎)交叉驗證正確性
派別選定:通行三合派;四化採通行表(庚干:陽武陰同;壬干:梁紫左武)
閏月處理:本引擎依 lunar-python 轉換之農曆月直接使用(閏月視同本月)
子時處理:僅處理早子時(00:00-01:00,日不進位);晚子時派別差異大,標記不支援
"""
from lunar_python import Solar

STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")
PALACE_NAMES = ["命宮","兄弟","夫妻","子女","財帛","疾厄","遷移","僕役","官祿","田宅","福德","父母"]

# 五虎遁:年干 -> 寅月起始天干 index
WUHU = {"甲":2,"己":2,"乙":4,"庚":4,"丙":6,"辛":6,"丁":8,"壬":8,"戊":0,"癸":0}

# 六十甲子納音五行 -> 局數(水2木3金4土5火6),採 lunar-python 標準納音表
from lunar_python.util import LunarUtil
_JU_NUM = {"水":2,"木":3,"金":4,"土":5,"火":6}
NAYIN_JU = {}
for i in range(60):
    gz = STEMS[i % 10] + BRANCHES[i % 12]
    nayin = LunarUtil.NAYIN[gz]  # 如 '海中金'
    wuxing = next(w for w in "金木水火土" if w in nayin)
    NAYIN_JU[gz] = _JU_NUM[wuxing]

# 四化表(通行):年干 -> (祿,權,科,忌)
SIHUA = {
    "甲": ("廉貞","破軍","武曲","太陽"),
    "乙": ("天機","天梁","紫微","太陰"),
    "丙": ("天同","天機","文昌","廉貞"),
    "丁": ("太陰","天同","天機","巨門"),
    "戊": ("貪狼","太陰","右弼","天機"),
    "己": ("武曲","貪狼","天梁","文曲"),
    "庚": ("太陽","武曲","太陰","天同"),
    "辛": ("巨門","太陽","文曲","文昌"),
    "壬": ("天梁","紫微","左輔","武曲"),
    "癸": ("破軍","巨門","太陰","貪狼"),
}

# 天魁/天鉞
KUI_YUE = {"甲":("丑","未"),"戊":("丑","未"),"庚":("丑","未"),
           "乙":("子","申"),"己":("子","申"),
           "丙":("亥","酉"),"丁":("亥","酉"),
           "辛":("午","寅"),
           "壬":("卯","巳"),"癸":("卯","巳")}
# 祿存
LUCUN = {"甲":"寅","乙":"卯","丙":"巳","戊":"巳","丁":"午","己":"午",
         "庚":"申","辛":"酉","壬":"亥","癸":"子"}
# 火鈴起宮(依年支三合)
HUO_LING_START = {  # 年支 -> (火星起宮, 鈴星起宮), 由該宮起子時順數至生時
    "寅":("丑","卯"),"午":("丑","卯"),"戌":("丑","卯"),
    "申":("寅","戌"),"子":("寅","戌"),"辰":("寅","戌"),
    "巳":("卯","戌"),"酉":("卯","戌"),"丑":("卯","戌"),
    "亥":("酉","戌"),"卯":("酉","戌"),"未":("酉","戌"),
}
# 天馬(年支)
TIANMA = {"寅":"申","午":"申","戌":"申","申":"寅","子":"寅","辰":"寅",
          "巳":"亥","酉":"亥","丑":"亥","亥":"巳","卯":"巳","未":"巳"}

def bidx(b): return BRANCHES.index(b)

class ZiweiChart:
    def __init__(self, solar_date, hour_branch_index, gender, leap_mode="split"):
        """solar_date: 'YYYY-M-D'; hour_branch_index: 0(早子)~11(亥); gender: '男'/'女'
        leap_mode: 'split'=閏月上半月算本月/下半月算下月(iztro 預設)
                   'current'=閏月整月算本月(另一派別)"""
        self.leap_mode = leap_mode
        y, m, d = map(int, solar_date.split("-"))
        solar = Solar.fromYmd(y, m, d)
        lunar = solar.getLunar()
        self.lunar_year = lunar.getYear()
        self.lunar_month = abs(lunar.getMonth())   # 閏月為負,取絕對值視同本月
        self.is_leap = lunar.getMonth() < 0
        self.lunar_day = lunar.getDay()
        self.year_gz = lunar.getYearInGanZhiByLiChun()  # 以立春換年(iztro 預設)
        self.year_stem = self.year_gz[0]
        self.year_branch = self.year_gz[1]
        self.hour = hour_branch_index
        self.gender = gender
        self._arrange()

    def _arrange(self):
        m, h = self.lunar_month, self.hour
        if self.is_leap and self.leap_mode == "split" and self.lunar_day > 15:
            m = m % 12 + 1  # 閏月下半月視為下一個月
        # 命宮/身宮
        self.ming = (2 + (m - 1) - h) % 12
        self.shen = (2 + (m - 1) + h) % 12
        # 宮干(五虎遁,由寅宮起)
        start = WUHU[self.year_stem]
        self.palace_stems = [None]*12
        for i in range(12):
            b = (2 + i) % 12
            self.palace_stems[b] = STEMS[(start + i) % 10]
        # 五行局(命宮干支納音)
        self.ju = NAYIN_JU[self.palace_stems[self.ming] + BRANCHES[self.ming]]
        # 紫微
        L, d = self.ju, self.lunar_day
        if d % L == 0:
            q, r = d // L, 0
        else:
            q = d // L + 1
            r = q * L - d
        pos = 2 + (q - 1)
        pos = pos - r if r % 2 == 1 else pos + r
        zw = pos % 12
        S = {}
        def put(name, p): S.setdefault(p % 12, []).append(name)
        # 紫微系(逆行)
        put("紫微", zw); put("天機", zw-1); put("太陽", zw-3)
        put("武曲", zw-4); put("天同", zw-5); put("廉貞", zw-8)
        # 天府系(順行)
        tf = (4 - zw) % 12
        put("天府", tf); put("太陰", tf+1); put("貪狼", tf+2); put("巨門", tf+3)
        put("天相", tf+4); put("天梁", tf+5); put("七殺", tf+6); put("破軍", tf+10)
        self.majors = S
        # 輔星
        M = {}
        def putm(name, p): M.setdefault(p % 12, []).append(name)
        putm("文昌", 10 - h); putm("文曲", 4 + h)
        putm("左輔", 4 + (m - 1)); putm("右弼", 10 - (m - 1))
        k, yv = KUI_YUE[self.year_stem]
        putm("天魁", bidx(k)); putm("天鉞", bidx(yv))
        lc = bidx(LUCUN[self.year_stem])
        putm("祿存", lc); putm("擎羊", lc + 1); putm("陀羅", lc - 1)
        hs, ls = HUO_LING_START[self.year_branch]
        putm("火星", bidx(hs) + h); putm("鈴星", bidx(ls) + h)
        putm("地劫", 11 + h); putm("地空", 11 - h)
        putm("天馬", bidx(TIANMA[self.year_branch]))
        self.minors = M
        # 四化(生年)
        lu, quan, ke, ji = SIHUA[self.year_stem]
        self.sihua = {lu: "祿", quan: "權", ke: "科", ji: "忌"}
        # 大限:命宮起,陽男陰女順行;起始歲=局數
        yang = STEMS.index(self.year_stem) % 2 == 0
        forward = (yang and self.gender == "男") or ((not yang) and self.gender == "女")
        self.decadal = {}
        for i in range(12):
            b = (self.ming + i) % 12 if forward else (self.ming - i) % 12
            start_age = self.ju + i * 10
            self.decadal[b] = (start_age, start_age + 9)

    def palace_name(self, branch_index):
        return PALACE_NAMES[(self.ming - branch_index) % 12]  # 兄弟宮在命宮逆時針方向

    def summary(self):
        lines = [f"農曆 {self.lunar_year}年{'閏' if self.is_leap else ''}{self.lunar_month}月{self.lunar_day}日 "
                 f"{BRANCHES[self.hour]}時 {self.year_gz}年 {self.gender} 五行局:{self.ju}"]
        for b in range(12):
            majors = ",".join(self.majors.get(b, []))
            minors = ",".join(self.minors.get(b, []))
            hua = ",".join(f"{s}化{self.sihua[s]}" for s in self.majors.get(b, []) + self.minors.get(b, []) if s in self.sihua)
            tag = []
            if b == self.ming: tag.append("命")
            if b == self.shen: tag.append("身")
            lines.append(f"{self.palace_stems[b]}{BRANCHES[b]} {self.palace_name(b)}{''.join(tag)} "
                         f"[{majors}] ({minors}) {hua} 大限{self.decadal[b][0]}-{self.decadal[b][1]}")
        return "\n".join(lines)

# ============ 擴充:時鐘輸入 / 廟旺利陷 / 命主身主 / 小限 / 大限四化 / 流年 ============
import json as _json, os as _os
_BR_PATH = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "brightness.json")
BRIGHTNESS = _json.load(open(_BR_PATH, encoding="utf-8")) if _os.path.exists(_BR_PATH) else {}

# 命主(命宮地支)/身主(年支)
MING_ZHU = {"子":"貪狼","丑":"巨門","亥":"巨門","寅":"祿存","戌":"祿存",
            "卯":"文曲","酉":"文曲","辰":"廉貞","申":"廉貞","巳":"武曲","未":"武曲","午":"破軍"}
SHEN_ZHU = {"子":"火星","午":"火星","丑":"天相","未":"天相","寅":"天梁","申":"天梁",
            "卯":"天同","酉":"天同","辰":"文昌","戌":"文昌","巳":"天機","亥":"天機"}
# 小限起宮(年支三合)
XIAOXIAN_START = {"寅":"辰","午":"辰","戌":"辰","申":"戌","子":"戌","辰":"戌",
                  "巳":"未","酉":"未","丑":"未","亥":"丑","卯":"丑","未":"丑"}

def clock_to_hour_index(date_str, hhmm):
    """時鐘時間 -> (排盤用日期, 時辰index)。23:00-23:59 進位到隔日子時。"""
    import datetime
    y, m, d = map(int, date_str.split("-"))
    hh, mm = map(int, hhmm.split(":"))
    dt = datetime.date(y, m, d)
    if hh == 23:
        dt += datetime.timedelta(days=1)
        return f"{dt.year}-{dt.month}-{dt.day}", 0
    return date_str, (hh + 1) // 2 % 12

def _ext(self):
    self.ming_zhu = MING_ZHU[BRANCHES[self.ming]]
    self.shen_zhu = SHEN_ZHU[self.year_branch]
ZiweiChart._ext = _ext
_old_arrange = ZiweiChart._arrange
def _arrange2(self):
    _old_arrange(self)
    self._ext()
ZiweiChart._arrange = _arrange2

def brightness_of(star, branch):
    return BRIGHTNESS.get(star, {}).get(branch, "")

def decadal_sihua(chart, branch_index):
    """大限四化:以大限所在宮之宮干起四化"""
    stem = chart.palace_stems[branch_index]
    lu, quan, ke, ji = SIHUA[stem]
    return {"祿": lu, "權": quan, "科": ke, "忌": ji, "干": stem}

def yearly_info(chart, solar_year):
    """流年:年干支(立春為界之近似,以年份直接推干支)、流年命宮、流年四化"""
    stem = STEMS[(solar_year - 4) % 10]
    branch = BRANCHES[(solar_year - 4) % 12]
    lu, quan, ke, ji = SIHUA[stem]
    return {"干支": stem + branch, "流年命宮": branch,
            "四化": {"祿": lu, "權": quan, "科": ke, "忌": ji}}

def xiaoxian_palace(chart, nominal_age):
    """小限:年支三合起宮,男順女逆,一歲一宮(虛歲)"""
    start = BRANCHES.index(XIAOXIAN_START[chart.year_branch])
    step = (nominal_age - 1) % 12
    pos = (start + step) % 12 if chart.gender == "男" else (start - step) % 12
    return pos

def san_fang_si_zheng(branch_index):
    """三方四正:本宮、對宮、三合二宮"""
    return [branch_index, (branch_index + 6) % 12, (branch_index + 4) % 12, (branch_index + 8) % 12]

# ============ 雜曜(24顆,依《全書》通行安星訣) ============
TIANGUAN = {"甲":"未","乙":"辰","丙":"巳","丁":"寅","戊":"卯","己":"酉","庚":"亥","辛":"酉","壬":"戌","癸":"午"}
TIANFU2 = {"甲":"酉","乙":"申","丙":"子","丁":"亥","戊":"卯","己":"寅","庚":"午","辛":"巳","壬":"午","癸":"巳"}
TIANCHU = {"甲":"巳","乙":"午","丙":"子","丁":"巳","戊":"午","己":"申","庚":"寅","辛":"午","壬":"酉","癸":"亥"}
GUCHEN_GUASU = {  # 年支 -> (孤辰, 寡宿)
    "亥":("寅","戌"),"子":("寅","戌"),"丑":("寅","戌"),
    "寅":("巳","丑"),"卯":("巳","丑"),"辰":("巳","丑"),
    "巳":("申","辰"),"午":("申","辰"),"未":("申","辰"),
    "申":("亥","未"),"酉":("亥","未"),"戌":("亥","未")}
XIANCHI = {"寅":"卯","午":"卯","戌":"卯","申":"酉","子":"酉","辰":"酉","巳":"午","酉":"午","丑":"午","亥":"子","卯":"子","未":"子"}
HUAGAI = {"寅":"戌","午":"戌","戌":"戌","申":"辰","子":"辰","辰":"辰","巳":"丑","酉":"丑","丑":"丑","亥":"未","卯":"未","未":"未"}
TIANWU_M = {1:"巳",2:"申",3:"寅",4:"亥",5:"巳",6:"申",7:"寅",8:"亥",9:"巳",10:"申",11:"寅",12:"亥"}  # 天巫按生月三合
TIANYUE = {1:"戌",2:"巳",3:"辰",4:"寅",5:"未",6:"卯",7:"亥",8:"未",9:"寅",10:"午",11:"戌",12:"寅"}
YINSHA = {1:"寅",2:"子",3:"戌",4:"申",5:"午",6:"辰",7:"寅",8:"子",9:"戌",10:"申",11:"午",12:"辰"}
JIESHEN_M = {1:"申",2:"申",3:"戌",4:"戌",5:"子",6:"子",7:"寅",8:"寅",9:"辰",10:"辰",11:"午",12:"午"}

def misc_stars(chart):
    """安24雜曜,回傳 {branch_index: [星名]}"""
    c = chart
    y = BRANCHES.index(c.year_branch)
    m, h, d = c._misc_month, c.hour, c.lunar_day
    M = {}
    def put(name, p): M.setdefault(p % 12, []).append(name)
    hongluan = (3 - y) % 12
    put("紅鸞", hongluan); put("天喜", hongluan + 6)
    put("天姚", 1 + m - 1); put("天刑", 9 + m - 1)
    put("天哭", 6 - y); put("天虛", 6 + y)
    gc, gs = GUCHEN_GUASU[c.year_branch]
    put("孤辰", BRANCHES.index(gc)); put("寡宿", BRANCHES.index(gs))
    put("咸池", BRANCHES.index(XIANCHI[c.year_branch]))
    put("華蓋", BRANCHES.index(HUAGAI[c.year_branch]))
    put("龍池", 4 + y); put("鳳閣", 10 - y)
    put("天才", c.ming + y); put("天壽", c.shen + y)
    # 三台/八座(由左輔/右弼起初一)
    zuofu = (4 + m - 1) % 12; youbi = (10 - (m - 1)) % 12
    put("三台", zuofu + d - 1); put("八座", youbi - (d - 1))
    # 恩光/天貴(由文昌/文曲起初一數至生日再退一步)
    wenchang = (10 - h) % 12; wenqu = (4 + h) % 12
    put("恩光", wenchang + d - 2); put("天貴", wenqu + d - 2)
    put("台輔", 6 + h); put("封誥", 2 + h)
    put("天官", BRANCHES.index(TIANGUAN[c.year_stem]))
    put("天福", BRANCHES.index(TIANFU2[c.year_stem]))
    put("天廚", BRANCHES.index(TIANCHU[c.year_stem]))
    put("天巫", BRANCHES.index(TIANWU_M[m]))
    put("天月", BRANCHES.index(TIANYUE[m]))
    put("陰煞", BRANCHES.index(YINSHA[m]))
    put("解神", BRANCHES.index(JIESHEN_M[m]))
    return M

# 記錄安星用月份(閏月分割後)供雜曜使用
_old_arrange3 = ZiweiChart._arrange
def _arrange4(self):
    m = self.lunar_month
    if self.is_leap and self.leap_mode == "split" and self.lunar_day > 15:
        m = m % 12 + 1
    self._misc_month = m
    _old_arrange3(self)
    self.misc = misc_stars(self)
ZiweiChart._arrange = _arrange4
