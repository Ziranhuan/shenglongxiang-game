from __future__ import annotations
import copy, json, math, os, random, sys, time, tkinter as tk
import tkinter.font as tkfont
import winsound
from datetime import datetime
from pathlib import Path
from tkinter import messagebox
from typing import Any, Callable, Dict, List, Optional, Set
from PIL import Image, ImageEnhance, ImageOps, ImageTk
from story import DEFAULT_STATE, STORY
WIDTH = 1280
HEIGHT = 720
RESAMPLE = getattr(Image, "Resampling", Image).LANCZOS
UI = {
  'ink': "#11130f",
  'ink_deep': "#090b08",
  'ink_panel': "#171a14",
  'ink_raised': "#242820",
  'paper': "#e8decb",
  'paper_dim': "#c9bea9",
  'paper_faint': "#9d9a90",
  'gold': "#b99a5e",
  'gold_bright': "#dbc58f",
  'gold_dark': "#66583d",
  'vermilion': "#8f382d",
  'vermilion_hover': "#a94b3c",
  'bamboo': "#647568",
  'bamboo_bright': "#87998a",
  'ash': "#95978f",
  'disabled': "#3b3f38",
  'danger': "#6e302a"}
BACKGROUND_VARIANTS: "Dict[str, str]" = {
  'chongren_archway': "ch2_old_street_arch.png",
  'chongren_teahouse': "tea_house.png",
  'umbrella_shop': "umbrella_shop.png",
  'old_opera_stage': "opera_stage.png",
  'river_pier_dusk': "riverside_wharf.png",
  'old_warehouse_steamer': "old_warehouse.png",
  'steamer_soot_marks_closeup': "steamer_marking.png",
  'recipe_page_2': "第二张配方页奖励图.png",
  'chapter2_title_cg': "ch2_title_card.png",
  'chongren_main_street': "ch2_old_street_arch.png",
  'teahouse_eaves': "tea_house.png",
  'tung_oil_shop': "umbrella_shop.png",
  'chongren_post_station': "ch2_old_street_arch.png",
  'opera_backstage': "opera_stage.png",
  'opera_account_room': "opera_stage.png",
  'river_pier_day': "riverside_wharf.png",
  'chapter1_steamer_cg': "chapter1_01_steamer.png",
  'chapter1_grandpa_xiaoman_cg': "chapter1_02_grandpa_xiaoman.png",
  'chapter1_open_shop_cg': "chapter1_03_xiaoman_open_shop.png",
  'xiaohe9_cg': "xiaohe9.png"}
BACKGROUND_FALLBACKS: "Dict[str, str]" = {
  'chongren_main_street': "chongren_archway",
  'teahouse_eaves': "chongren_teahouse",
  'tung_oil_shop': "chongren_archway",
  'chongren_post_station': "chongren_archway",
  'opera_backstage': "old_opera_stage",
  'opera_account_room': "old_opera_stage",
  'river_pier_day': "river_pier_dusk",
  'bamboo_workshop': "shop_interior"}
PORTRAIT_VARIANTS: "Dict[str, Dict[str, str]]" = {'爷爷':{
   '平静': "lin_grandpa_calm.png",
   '专注': "lin_grandpa_focused.png",
   '淡笑': "lin_grandpa_smile.png",
   '认真': "lin_grandpa_serious.png",
   '示范': "林爷爷示范.png",
   '惊喜': "林爷爷惊喜.png",
   '欣慰': "林爷爷欣慰.png",
   '忍笑': "林爷爷忍笑.png",
   '疲惫': "林爷爷疲惫.png",
   '审视': "lin_grandpa_examining.png",
   '无奈': "lin_grandpa_helpless.png",
   '避而不答': "林爷爷避而不答.png",
   '一般': "lin_grandpa_normal.png",
   '_default': "lin_grandpa_normal.png"}, 
 '小满':{
   '侧影': "lin_xiaoman_side.png",
   '挽袖': "lin_xiaoman_roll_sleeves.png",
   '疑惑': "lin_xiaoman_confused.png",
   '专注': "林小满专注.png",
   '松气': "林小满松气.png",
   '若有所思': "林小满若有所思.png",
   '担心': "林小满担心.png",
   '慌张': "lin_xiaoman_urgent.png",
   '坚决': "lin_xiaoman_determined.png",
   '催促': "林小满催促.png",
   '独自': "lin_xiaoman_alone.png",
   '低声念': "林小满低声念.png",
   '思索': "林小满思索.png",
   '收好纸条': "林小满收好纸条.png",
   '思考': "林小满思考.png",
   '翻牌': "林小满翻牌.png",
   '看钟': "林小满看钟.png",
   '权衡': "林小满权衡.png",
   '决断': "林小满决断.png",
   '紧张': "林小满紧张.png",
   '意外': "林小满意外.png",
   '看面团': "林小满看面团.png",
   '克制': "林小满克制.png",
   '迟疑': "林小满迟疑.png",
   '直视': "林小满直视.png",
   '戒备': "林小满戒备.png",
   '皱眉': "林小满皱眉.png",
   '叫住对方': "林小满叫住对方.png",
   '愤怒': "林小满愤怒.png",
   '歉意': "林小满歉意.png",
   '一愣': "林小满一愣.png",
   '认真': "林小满认真.png",
   '惭愧': "林小满惭愧.png",
   '低头': "林小满低头.png",
   '震惊': "林小满震惊.png",
   '握紧配方': "林小满握紧配方.png",
   '一般': "lin_xiaoman_normal.png",
   '苦笑': "林小满歉意.png",
   '满意': "林小满若有所思.png",
   '看食谱': "林小满看面团.png",
   '期待': "林小满认真.png",
   '品尝': "林小满若有所思.png",
   '_default': "lin_xiaoman_normal.png"}, 
 '祝小禾':{
   '着急': "zhu_xiaohe_urgent.png",
   '机灵': "zhu_xiaohe_clever.png",
   '迟疑': "祝小禾迟疑.png",
   '意外': "祝小禾意外.png",
   '权衡': "祝小禾权衡.png",
   '思考': "祝小禾思考.png",
   '思索': "祝小禾思索.png",
   '若有所思': "祝小禾若有所思.png",
   '看钟': "祝小禾看钟.png",
   '低声念': "祝小禾低声念.png",
   '大喊': "祝小禾大喊.png",
   '认真': "祝小禾思考.png",
   '认真讲解': "祝小禾权衡.png",
   '_default': "zhu_xiaohe_normal.png"}, 
 '王伯':{
   '平静': "王伯（茶馆老板）平静.png",
   '窘迫': "王伯（茶馆老板）被戳穿的窘迫.png",
   '松动苦笑': "王伯（茶馆老板）松动苦笑.png",
   '坚决拒绝': "王伯（茶馆老板）坚决拒绝.png",
   '感动': "王伯（茶馆老板）感动.png",
   '_default': "王伯（茶馆老板）平静.png"}, 
 '老金':{
   '冷淡防备': "修伞老金冷淡防备.png",
   '惊讶停顿': "修伞老金惊讶停顿.png",
   '松动': "修伞老金松动.png",
   '专注工作': "修伞老金专注工作.png",
   '释然': "修伞老金释然.png",
   '_default': "修伞老金冷淡防备.png"}, 
 '陈班主':{
   '圆滑寒暄': "陈班主圆滑寒暄.png",
   '心虚': "陈班主心虚.png",
   '恼怒': "陈班主恼怒.png",
   '退让': "陈班主退让.png",
   '真诚': "陈班主真诚.png",
   '_default': "陈班主正常.png"}, 
 '顾客':{
   '工装剪影': "工装剪影.png",
   '焦急剪影': "焦急剪影.png",
   '意外剪影': "意外剪影.png",
   '犹豫剪影': "犹豫剪影.png",
   '笑着挥手剪影': "笑着挥手剪影.png",
   '学生剪影': "学生剪影.png",
   '兴奋剪影': "兴奋剪影.png",
   '认真剪影': "认真剪影.png",
   '期待剪影': "期待剪影.png",
   '失落剪影': "失落剪影.png",
   '微笑剪影': "微笑剪影.png",
   '_default': "工装剪影.png"}, 
 '陈伯':{
   '平静': "平静陈伯.png",
   '沉默': "沉默陈伯.png",
   '犹豫': "犹豫陈伯.png",
   '欣慰': "欣慰陈伯.png",
   '复杂': "复杂陈伯.png",
   '摆手': "摆手陈伯.png",
   '温和': "温和陈伯.png",
   '_default': "平静陈伯.png"}, 
 '裘阿婆':{
   '不动声色': "qiu_apo_budong.png",
   '看向角落': "qiu_apo_kanxiangjiaoluo.png",
   '平静': "qiu_apo_pingjing.png",
   '笃定': "qiu_apo_duding.png",
   '怀念': "qiu_apo_huainian.png",
   '欣慰': "qiu_apo_xinwei.png",
   '温和': "qiu_apo_wenhe.png",
   '担心': "qiu_apo_danxin.png",
   '掏出旧纸': "qiu_apo_taochujiuzhi.png",
   '郑重': "qiu_apo_zhengzhong.png",
   '回首': "qiu_apo_huishou.png",
   '_default': "qiu_apo_pingjing.png"},
 '张思铭':{
   '进门': "学生剪影.png",
   '意外': "意外剪影.png",
   '解释': "认真剪影.png",
   '请求': "期待剪影.png",
   '凝重': "认真剪影.png",
   '微笑': "微笑剪影.png",
   '学生': "学生剪影.png",
   '_default': "学生剪影.png"},
 '赵建国':{
   '认真': "工装剪影.png",
   '期待': "期待剪影.png",
   '凝重': "焦急剪影.png",
   '意外': "意外剪影.png",
   '失落': "失落剪影.png",
   '欣慰': "微笑剪影.png",
   '平静': "认真剪影.png",
   '_default': "工装剪影.png"},
 '外婆':{
   '电话': "qiu_apo_pingjing.png",
   '温暖': "qiu_apo_wenhe.png",
   '_default': "qiu_apo_pingjing.png"},
 '周奶奶':{
   '微笑': "微笑剪影.png",
   '_default': "微笑剪影.png"},
 '周砚':{
   '兴奋': "兴奋剪影.png",
   '演唱': "认真剪影.png",
   '_default': "认真剪影.png"},
 '刘奶奶':{
   '温暖': "微笑剪影.png",
   '释然': "微笑剪影.png",
   '_default': "微笑剪影.png"},
 '王伯江':{
   '严肃': "认真剪影.png",
   '书写': "工装剪影.png",
   '_default': "认真剪影.png"},
 '王家禾':{
   '严肃': "工装剪影.png",
   '_default': "工装剪影.png"},
 '小笼包':{
   '胖包子': "期待剪影.png",
   '打招呼': "笑着挥手剪影.png",
   '微笑': "微笑剪影.png",
   '挥纸': "笑着挥手剪影.png",
   '_default': "微笑剪影.png"},
 '工程师小满':{
   '承认': "认真剪影.png",
   '坦白': "意外剪影.png",
   '标准': "工装剪影.png",
   '_default': "工装剪影.png"},
 '陈师傅':{
   '专注': "认真剪影.png",
   '严肃': "工装剪影.png",
   '_default': "认真剪影.png"},
 '黑手套':{
   '背影': "black_glove_back.png",
   '远景剪影': "black_glove_far_silhouette.png",
   '手部特写': "black_glove_hand_closeup.png",
   '剪影': "black_glove_silhouette.png",
   '_default': "black_glove_silhouette.png"},
 '祝小禾2':{
   '默认': "xiaohe9.png",
   '_default': "xiaohe9.png"}}
PORTRAIT_SIDES = {
 "陈伯","裘阿婆","张思铭","顾客","王伯","老金","陈班主","赵建国",
 "周奶奶","周砚","刘奶奶","王伯江","王家禾","工程师小满","陈师傅","黑手套","祝小禾2"}
EVIDENCE_ICONS: "Dict[str, str]" = {
  '违约金欠条': "违约金欠条.png",
  '屋檐老照片': "屋檐老照片.png",
  '新茶壶口供': "新茶壶口供.png",
  '熏黑菜单碎片': "熏黑菜单碎片.png",
  '桐油铺闲话': "桐油铺闲话.png",
  '未完工的伞': "未完工的伞.png",
  '每年寄伞口供': "每年寄伞口供.png",
  '刻字伞骨': "刻字伞骨.png",
  '旧节目单': "旧节目单.png",
  '后台改建口供': "后台改建口供.png",
  '免费午场账册': "免费午场账册.png",
  '戏台旧木签': "戏台旧木签.png",
  '河埠头目击口供': "河埠头目击口供.png",
  '茶馆转租合同': "茶馆转租合同.png",
  '转租合同副本': "转租合同副本.png",
  '新茶壶订金单': "新茶壶订金单.png",
  '学徒寄件单': "学徒寄件单.png",
  '学徒回信封': "学徒回信封.png",
  '戏台维修账': "戏台维修账.png",
  '戏班演出名单': "戏班演出名单.png",
  '后台旧钥匙': "后台旧钥匙.png",
  '沈梨来信': "沈梨来信.png",
  '仓库门牌拓印': "仓库门牌拓印.png",
  '蒸笼底部拓印': "蒸笼底部拓印.png",
  '旧仓库借用册': "旧仓库借用册.png",
  '蒸笼背面粉笔字': "蒸笼背面粉笔字.png"}
CODEX = {'characters':{'name':"人物",
  'entries':[
   {'name':"林小满",
    'node':"c001",  'desc':'22 岁，工科毕业，投了三十七份简历石沉大海。外公去世后回到嵊州，发现缺页食谱，决定试试做一笼包子。'},
   {'name':"林爷爷（外公）",
    'node':"c004",  'desc':'做了一辈子包子。留下《林氏包子》手账，老面配方那页被人撕掉。人已走了，手艺还在纸页里等着。'},
   {'name':"张思铭",
    'node':"z002",  'desc':'25 岁，外地调来嵊州分公司上班。外公在的时候天天来买包子。第一笼就尝出这不是林叔的包子。'},
   {'name':"迟迟",
    'node':"z2_006",  'desc':"五岁幼儿园女孩，扎羊角辫。她说胖包子「肉肉会先碰到嘴唇」，说露馅的包子「味道先跑出来打招呼」。"},
   {'name':"迟迟妈妈",
    'node':"z2_005",  'desc':"匆匆忙忙的年轻妈妈，把迟迟寄存在早餐店十分钟。"},
   {'name':"工程师小满",
    'node':"z2_2E_001",  'desc':"林小满脑中的工科执念幻影。穿白大褂、戴眼镜、拿游标卡尺，强调数据与标准。心灵对质的对象。"},
   {'name':"赵建国",
    'node':"z5_s1_003",  'desc':"嵊味食品创始人，速冻小笼包厂主。父亲九八年病重时吃过外公的包子，找了林家二十年。从买老面肥到学养面，他开始把生产上的经验与亲手养面的手感放在一起，也想起父亲当年惦记的那一口。"}]},
 'locations':{'name':"地点",
  'entries':[
   {'name':"老城早餐街",
    'node':"c001",  'desc':"故事开始的地方。清晨五点半，整条街先被一锅水叫醒。"},
   {'name':"老街早餐店",
    'node':"z2_001",  'desc':"林小满回到的早餐店。墙上毛笔菜单、竹编小板凳、案板旧刀痕、门口老槐树——每一样都藏着外公的影子。"},
   {'name':"黄泽",
    'node':None,  'hint':"六个地名之一，藏在湿纸条的墨迹里。"},
   {'name':"长乐",
    'node':None,  'hint':"六个地名之一，藏在湿纸条的墨迹里。"},
   {'name':"甘霖",
    'node':None,  'hint':"六个地名之一，藏在湿纸条的墨迹里。"},
   {'name':"石璜",
    'node':None,  'hint':"六个地名之一，藏在湿纸条的墨迹里。"},
   {'name':"王羲之故居",
    'node':None,  'hint':"记忆与传承之地，笔墨要落到手上。"},
   {'name':"百丈飞瀑",
    'node':None,  'hint':"山路上的秘密，蒸汽之外还有山水。"},
   {'name':"越剧小镇",
    'node':None,  'hint':"越剧唱腔在这里飘出，周奶奶的六老姐妹和过门的声音都在里头。"},
   {'name':"竹行街",
    'node':"z5_preface2",  'desc':"崇仁古镇的包子铺所在的街。青石板、老台门、越剧调子，赵建国的车每天从街口过。"},
   {'name':"嵊州小吃共富产业园",
    'node':"z5_s5_001",  'desc':"甘霖镇黄箭坂村，占地近八十亩。百米玻璃廊道串联生产工序，钢制传送带与竹编笼屉分立两侧。"},
   {'name':"百味节会场",
    'node':None,  'hint':"全城小吃铺亮手艺的主会场，终章对决之地。"}]},
 'foods':{'name':"小吃",
  'entries':[
   {'name':"嵊州小笼包", 
    'node':"c007",  'desc':"老面发面、鲜肉馅、现包现蒸。七褶不是造型，是给汤汁留路。"},
   {'name':"老面引子", 
    'node':"t003",  'desc':"老铺养了多年的面种。晨露水，隔夜醒。断了，包子就没了魂。"},
   {'name':"榨面", 
    'node':"q001",  'desc':"嵊州传统面食，裘阿婆年轻时的拿手活之一。"},
   {'name':"香榧", 
    'node':None,  'hint':"山里的坚果，厚重回甘，可入馅。"},
   {'name':"越乡龙井", 
    'node':None,  'hint':"清香回甘，可入馅，也可泡一壶等茶凉。"},
   {'name':"桃形李", 
    'node':None,  'hint':"酸甜，节庆限定的那一口。"}]}, 
 'recipes':{'name':"配方", 
  'entries':[
   {'name':"失传老面配方·残页一", 
    'node':"q012",  'desc':"老面第一引：晨露水，隔夜醒。第一褶，先记住早起的人。"},
   {'name':"失传老面配方·残页二", 
    'node':"z2_end_001",  'desc':"第二褶，先学会欠一个人情，再学会还。"}]}}

class ScaledCanvas(tk.Canvas):
    __doc__ = "Render the fixed 16:9 game layout at the current window scale."

    def __init__(self, master, logical_width, logical_height, **kwargs):
        (super().__init__)(master, width=logical_width, height=logical_height, **kwargs)
        self.logical_width = logical_width
        self.logical_height = logical_height
        self.scale_factor = 1.0
        self.offset_x = 0.0
        self.offset_y = 0.0

    def refresh_viewport(self) -> "None":
        view_width = self.winfo_width()
        view_height = self.winfo_height()
        if view_width <= 1 or view_height <= 1:
            view_width = self.logical_width
            view_height = self.logical_height
        self.scale_factor = min(view_width / self.logical_width, view_height / self.logical_height)
        content_width = self.logical_width * self.scale_factor
        content_height = self.logical_height * self.scale_factor
        self.offset_x = (view_width - content_width) / 2
        self.offset_y = (view_height - content_height) / 2

    def content_size(self) -> "tuple":
        return (
         max(1, int(round(self.logical_width * self.scale_factor))),
         max(1, int(round(self.logical_height * self.scale_factor))))

    def _scaled_coords(self, coords: "Any") -> "List[float]":
        if len(coords) == 1 and isinstance(coords[0], (list, tuple)):
            coords = coords[0]
        transformed = []
        for (index, value) in enumerate(coords):
            offset = self.offset_x if index % 2 == 0 else self.offset_y
            transformed.append(float(value) * self.scale_factor + offset)
        return transformed

    def _scaled_options(self, options: "Dict[str, Any]", scale_font: "bool"=False) -> "Dict[str, Any]":
        options = dict(options)
        if "width" in options:
            if isinstance(options["width"], (int, float)):
                options["width"] = max(1, int(round(options["width"] * self.scale_factor)))
        if scale_font and "font" in options:
            font = options["font"]
            if isinstance(font, (tuple, list)) and len(font) >= 2:
                if isinstance(font[1], (int, float)):
                    options["font"] = (font[0], max(1, int(round(font[1] * self.scale_factor))), *font[2:])
        return options

    def create_rectangle(self, *coords, **options):
        return (super().create_rectangle)(*(self._scaled_coords)(coords), **self._scaled_options(options))

    def create_oval(self, *coords, **options):
        return (super().create_oval)(*(self._scaled_coords)(coords), **self._scaled_options(options))

    def create_arc(self, *coords, **options):
        return (super().create_arc)(*(self._scaled_coords)(coords), **self._scaled_options(options))

    def create_line(self, *coords, **options):
        return (super().create_line)(*(self._scaled_coords)(coords), **self._scaled_options(options))

    def create_polygon(self, *coords, **options):
        return (super().create_polygon)(*(self._scaled_coords)(coords), **self._scaled_options(options))

    def create_text(self, x, y, **options):
        (sx, sy) = self._scaled_coords((x, y))
        opts = self._scaled_options(options, scale_font=True)
        # 全屏或缩放下大字号粗体字间距不足：扩大换行宽度并减小粗体字号比例
        font = opts.get("font")
        scale = self.scale_factor
        if isinstance(font, (tuple, list)) and len(font) >= 2:
            size = font[1] if isinstance(font[1], (int, float)) else 0
            weight = font[2] if len(font) >= 3 else "normal"
            # 对超过 18 号的粗体字，在高缩放下略微降低字号，避免笔画重叠
            if weight == "bold" and size >= 18 and scale > 1.1:
                shrink = 1.0 - 0.03 * min(scale - 1.0, 1.5)
                new_size = max(1, int(round(size * shrink)))
                font_list = list(font)
                font_list[1] = new_size
                opts["font"] = tuple(font_list)
            # 对设置了 width（换行宽度）的文本，高缩放下放宽一些以避免字拥挤
            if "width" in opts and isinstance(opts["width"], (int, float)):
                widen = 1.0
                if scale > 1.15:
                    widen += 0.05 * (scale - 1.15)
                if weight == "bold" and size >= 16:
                    widen += 0.04
                opts["width"] = max(40, int(round(opts["width"] * widen)))
        return (super().create_text)(sx, sy, **opts)

    def create_image(self, x, y, **options):
        (sx, sy) = self._scaled_coords((x, y))
        return (super().create_image)(sx, sy, **options)

    def coords(self, tag_or_id, *coords):
        if coords:
            return (super().coords)(tag_or_id, *self._scaled_coords(coords))
        physical = super().coords(tag_or_id)
        logical = []
        for (index, value) in enumerate(physical):
            offset = self.offset_x if index % 2 == 0 else self.offset_y
            logical.append((value - offset) / self.scale_factor)

        return logical


def json_safe_state(state: "Dict[str, Any]") -> "Dict[str, Any]":
    """返回可安全交给存档层的独立状态副本。"""
    return copy.deepcopy(state)


class SaveManager:
    VALID_SLOTS = ('auto', 'slot1', 'slot2', 'slot3')

    def __init__(self, root: "Path") -> "None":
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self.load_errors = {}

    def path_for(self, slot: "str") -> "Path":
        if slot not in self.VALID_SLOTS:
            raise ValueError("Unknown save slot: %s" % slot)
        return self.root / (slot + ".json")

    def exists(self, slot: "str") -> "bool":
        return self.path_for(slot).is_file()

    def save(self, slot: "str", state: "Dict[str, Any]") -> "None":
        payload = {'version':1, 
         'timestamp':datetime.now().isoformat(timespec="seconds"), 
         'state':json_safe_state(state)}
        target = self.path_for(slot)
        temp = target.with_suffix(".tmp")
        temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(target)

    @staticmethod
    def validate_state(state: "Any") -> "None":
        """校验已知字段，允许后续玩法增加 JSON 状态，不接受损坏的容器内容。"""
        if not isinstance(state, dict):
            raise ValueError("进度 state 必须是对象")

        def validate_json(value):
            if value is None or isinstance(value, (str, bool, int)):
                return
            if isinstance(value, float) and math.isfinite(value):
                return
            if isinstance(value, list):
                for item in value:
                    validate_json(item)
                return
            if isinstance(value, dict) and all(isinstance(key, str) for key in value):
                for item in value.values():
                    validate_json(item)
                return
            raise ValueError("进度包含无效数据")

        validate_json(state)
        for key, default in DEFAULT_STATE.items():
            if key not in state:
                continue  # 较早存档缺少的新字段由 normalize_state 补全
            value = state[key]
            if key in ('pet_pos_x', 'pet_pos_y'):
                valid = type(value) in (int, float) and math.isfinite(value)
            elif isinstance(default, bool):
                valid = type(value) is bool
            elif isinstance(default, int):
                valid = type(value) is int
            else:
                valid = isinstance(value, type(default))
            if not valid:
                raise ValueError("字段 %s 类型错误" % key)
            if isinstance(default, list) and not all(isinstance(item, str) for item in value):
                raise ValueError("字段 %s 必须是文字列表" % key)
        for key in ('choices', 'investigation_resume'):
            if key in state and (not isinstance(state[key], dict) or
                                 not all(isinstance(value, str) for value in state[key].values())):
                raise ValueError("字段 %s 的记录格式错误" % key)
        if 'confrontation_misses' in state:
            values = state['confrontation_misses']
            if not isinstance(values, dict) or not all(type(value) is int and value >= 0 for value in values.values()):
                raise ValueError("对质失误次数格式错误")
        if 'text_speed' in state and state['text_speed'] < 0:
            raise ValueError("文字速度不能小于零")
        if 'minigame_results' in state:
            results = state['minigame_results']
            if not isinstance(results, dict):
                raise ValueError("小游戏结果必须是对象")
            for result in results.values():
                if not isinstance(result, dict):
                    raise ValueError("小游戏结果记录格式错误")
                if 'quality' in result and not isinstance(result['quality'], str):
                    raise ValueError("小游戏评价格式错误")
                if 'average' in result and type(result['average']) not in (int, float):
                    raise ValueError("小游戏均分格式错误")
                if 'stages' in result and (not isinstance(result['stages'], list) or
                                           not all(type(score) in (int, float) for score in result['stages'])):
                    raise ValueError("小游戏分项成绩格式错误")

    @classmethod
    def validate_payload(cls, payload: "Any") -> "Dict[str, Any]":
        if not isinstance(payload, dict):
            raise ValueError("存档内容必须是对象")
        if type(payload.get('version')) is not int or payload['version'] != 1:
            raise ValueError("存档版本不受支持")
        if 'timestamp' in payload and not isinstance(payload['timestamp'], str):
            raise ValueError("存档时间格式错误")
        cls.validate_state(payload.get('state'))
        return payload

    def load(self, slot: "str") -> "Optional[Dict[str, Any]]":
        target = self.path_for(slot)
        self.load_errors.pop(slot, None)
        try:
            if not target.exists():
                return None
            payload = json.loads(target.read_text(encoding="utf-8"))
            return self.validate_payload(payload)
        except (OSError, ValueError, TypeError, UnicodeError, RecursionError) as exc:
            self.load_errors[slot] = "存档无法读取：%s" % exc
            return None

    def delete(self, slot: "str") -> "bool":
        target = self.path_for(slot)
        try:
            target.unlink()
        except FileNotFoundError:
            return False

    def newest_slot(self) -> "Optional[str]":
        candidates = []
        for slot in self.VALID_SLOTS:
            path = self.path_for(slot)
            if path.exists():
                if self.load(slot) is not None:
                    candidates.append((path.stat().st_mtime, slot))

        if candidates:
            return max(candidates)[1]


class MiniGame:
    TITLE = "一笼 · 三道手上功夫"
    STAGE_NAMES = ('擀皮', '收廿二褶', '蒸制')
    SCORE_LABELS = ('圆度', '廿二褶', '火候')
    RESULT_TITLE = "出 笼"
    RESULT_BUTTON = "收 下 这 笼"
    RESULT_LINES = {'惊艳':"蒸汽散开，廿二个褶口像同时醒了过来。", 
     '合格':"火候稳稳落住，这一笼能端上桌。", 
     '普通':"模样不齐，好在热气和诚意都还在。"}

    def __init__(self, app: "'GameApp'", node: "Dict[str, Any]") -> "None":
        self.app = app
        self.node = node
        self.stage = 0
        self.scores = []
        self.job = None
        self.done = False
        self.result_ready = False
        self.result_quality = ""
        self.result_average = 0.0
        self.pointer = 0.0
        self.direction = 1.0
        self.stage_started = time.perf_counter()
        self.pleat_index = 0
        self.pleat_scores = []
        self.steam_value = 0.0
        self.result_next = node.get("next", "")
        base = {'tutorial':0.75, 
         'normal':1.0,  'hard':1.18}.get(node.get("difficulty", "normal"), 1.0)
        self.speed_factor = base * (0.82 if app.state.get("assist_mode", True) else 1.0)
        self.replay = False
        self.fire_up = False

    @property
    def craft_bonus(self) -> "int":
        """手艺成长带来的判定区加宽点数（剧情与关卡内制作同样受益）。"""
        return int(self.app.state.get("craft", 0))

    def start(self) -> "None":
        self.app.mode = "minigame"
        self.app.cancel_jobs()
        buff = int(self.app.state.get("steam_buff", 0))
        self.fire_up = False
        if buff > 0:
            if self.node.get("gameplay", "craft") in ('craft', 'rush_pack', 'photo_layout'):
                self.fire_up = True
                self.app.state["steam_buff"] = buff - 1
                self.app.autosave()
        self.render_stage()

    def stop(self) -> "None":
        if self.job:
            try:
                self.app.root.after_cancel(self.job)
            except tk.TclError:
                pass
            else:
                self.job = None

    def _fit_stage_titles(self, title_text: "str", title_family: "str", title_base_size: "int", label_text: "str", label_family: "str", label_base_size: "int", title_y: "int"=54, label_y: "int"=91, gap_needed: "int"=4, title_min: "int"=14, label_min: "int"=7) -> "tuple":
        """大标题(TITLE)与小标题(order_label)垂直间距不够时，先缩小小标题、再缩小大标题，直到不再重叠。用真实画布探测代替字体度量，避免误差。"""
        app = self.app

        def probe_bbox(text, family, size, y):
            item = app.canvas.create_text(72, y, anchor="w", text=text, font=(family, size, "bold"))
            box = app.canvas.bbox(item)
            app.canvas.delete(item)
            return box

        title_size = title_base_size
        label_size = label_base_size
        while True:
            title_box = probe_bbox(title_text, title_family, title_size, title_y)
            label_box = probe_bbox(label_text, label_family, label_size, label_y)
            gap = label_box[1] - title_box[3]
            if gap >= gap_needed or label_size <= label_min and title_size <= title_min:
                break
            if label_size > label_min:
                label_size -= 1
            else:
                title_size -= 1
        return (
         title_size, label_size)

    def base_screen(self, action_label, show_action=True, button_label='落 手'):
        app = self.app
        app.clear_canvas()
        bg_key = self.node.get("game_config", {}).get("background", "food_craft")
        app.draw_background(bg_key, brightness=0.66)
        app.draw_scrim("medium")
        app.canvas.create_rectangle(0, 0, 7, 122, fill=(UI["vermilion"]), outline="")
        app.canvas.create_line(70, 119, 1210, 119, fill=(UI["gold_dark"]), width=1)
        order_label = self.node.get("order_label", "第一笼")
        (title_size, label_size) = self._fit_stage_titles(self.TITLE, app.display_font_family, 26, order_label, app.font_family, 12, title_y=50, label_y=84, title_min=12, label_min=6)
        app.canvas.create_text(72,
          50,
          anchor="w",
          text=(self.TITLE),
          fill=(UI["paper"]),
          font=(app.display_font(title_size, "bold")))
        app.canvas.create_text(72,
          84,
          anchor="w",
          text=order_label,
          fill=(UI["gold_bright"]),
          font=(app.font(label_size, "bold")))
        if self.fire_up:
            app.canvas.create_text((WIDTH - 72),
              50,
              anchor="e",
              text="旺 火",
              fill=(UI["vermilion_hover"]),
              font=(app.display_font(18, "bold")))
        for (index, name) in enumerate(self.STAGE_NAMES):
            if len(self.STAGE_NAMES) <= 3:
                stage_step = 110
                label_font = 11
                label_max = 10
                start_x = 858
            else:
                stage_step = 95
                label_font = 9
                label_max = 6
                start_x = 810
            display_name = name[:label_max] + "…" if len(name) > label_max else name
            x = start_x + index * stage_step
            active = index == self.stage
            complete = index < self.stage
            color = UI["vermilion"] if active else UI["bamboo_bright"] if complete else UI["disabled"]
            app.canvas.create_rectangle(x, 50, (x + 24), 74, fill=color, outline=(UI["gold_dark"] if active else ""))
            app.canvas.create_text((x + 12),
              62,
              text=(str(index + 1)),
              fill=(UI["paper"]),
              font=(app.font(10, "bold")))
            app.canvas.create_text((x + 12),
              88,
              text=display_name,
              fill=(UI["paper"] if active else UI["paper_faint"]),
              font=(app.font(label_font, "bold" if active else "normal")))

        app.canvas.create_text((WIDTH // 2),
          618,
          text=action_label,
          fill=(UI["paper_dim"]),
          font=(app.font(15)))
        if show_action:
            app.draw_button((WIDTH // 2 - 120),
              646,
              240,
              48,
              button_label,
              (self.action),
              primary=True)

    def render_stage(self) -> "None":
        self.stop()
        if self.stage == 0:
            self.stage_started = time.perf_counter()
            self.render_rolling()
        elif self.stage == 1:
            self.render_pleating()  # 重绘只恢复画面，不重置已完成褶数、分数或当前节拍
        elif self.stage == 2:
            self.render_steaming()

    def render_rolling(self) -> "None":
        self.base_screen("让擀面杖停在金色圆度内")
        c = self.app.canvas
        center_x, center_y = WIDTH // 2, 330
        c.create_oval((center_x - 120),
          (center_y - 120),
          (center_x + 120),
          (center_y + 120),
          fill="#dcc59c",
          outline="#f4e3be",
          width=4)
        for radius in (78, 110):
            c.create_oval((center_x - radius),
              (center_y - radius),
              (center_x + radius),
              (center_y + radius),
              outline="#b69d73",
              dash=(5, 5),
              width=2)

        self.track_x = 310
        self.track_y = 504
        self.track_w = 660
        difficulty = self.node.get("difficulty", "normal")
        zone_w = {'tutorial':210,  'normal':150,  'hard':105}.get(difficulty, 150)
        zone_w += self.craft_bonus * 3
        if self.fire_up:
            zone_w += 42
        if self.app.state.get("assist_mode", True):
            zone_w += 34
        self.zone_center = WIDTH // 2 + random.randint(-55, 55)
        self.zone_w = zone_w
        c.create_rectangle((self.track_x),
          (self.track_y),
          (self.track_x + self.track_w),
          (self.track_y + 18),
          fill="#2d332e",
          outline="#8b9189")
        c.create_rectangle((self.zone_center - zone_w // 2),
          (self.track_y),
          (self.zone_center + zone_w // 2),
          (self.track_y + 18),
          fill="#c49c4e",
          outline="")
        c.create_rectangle((self.zone_center - zone_w // 6),
          (self.track_y - 2),
          (self.zone_center + zone_w // 6),
          (self.track_y + 20),
          fill="#f1d18a",
          outline="")
        self.pointer = 0.05
        self.direction = 1.0
        self.pointer_item = c.create_polygon(0, 0, 0, 0, 0, 0, fill="#f4f0e7", outline="")
        self.tick_rolling()

    def tick_rolling(self) -> "None":
        if self.done or self.stage != 0:
            return
        self.pointer += self.direction * 0.012 * self.speed_factor
        if self.pointer >= 1.0:
            self.pointer = 1.0
            self.direction = -1.0
        elif self.pointer <= 0.0:
            self.pointer = 0.0
            self.direction = 1.0
        x = self.track_x + self.track_w * self.pointer
        y = self.track_y
        self.app.canvas.coords(self.pointer_item, x - 10, y - 16, x + 10, y - 16, x, y - 2)
        self.job = self.app.root.after(16, self.tick_rolling)

    def render_pleating(self) -> "None":
        # 分两轮完成廿二褶：第一轮 1-11，第二轮 12-22
        label_offset = 0 if self.pleat_index < 11 else 11
        round_label = "（上半·1-11褶）" if self.pleat_index < 11 else "（下半·12-22褶）"
        self.base_screen("金圈收紧到褶点时落手 · 共廿二褶 %s" % round_label)
        c = self.app.canvas
        cx, cy = WIDTH // 2, 345
        c.create_oval((cx - 135), (cy - 135), (cx + 135), (cy + 135), fill="#ddc9a6", outline="#f3e7cc", width=4)
        self.pleat_points = []
        self.pleat_dot_items = []
        total_round = 11
        for index in range(total_round):
            real_index = label_offset + index
            angle = -math.pi / 2 + index * (2 * math.pi / total_round)
            x = cx + math.cos(angle) * 94
            y = cy + math.sin(angle) * 94
            self.pleat_points.append((x, y))
            completed = real_index < self.pleat_index
            dot = c.create_oval((x - 16), (y - 16), (x + 16), (y + 16), fill=(UI['bamboo'] if completed else "#7c6d54"), outline="#ead6aa", width=2, tags=('pleat_dot', ))
            self.pleat_dot_items.append(dot)
            c.create_text(x, y, text=(str(real_index + 1)), fill="#f4ebd8", font=(self.app.font(11, "bold")), tags=('pleat_num', ))

        self.pleat_ring = c.create_oval(0, 0, 0, 0, outline="#f3d178", width=5)
        self.pleat_caption = c.create_text(cx,
          cy,
          text="第%d褶" % (self.pleat_index + 1),
          fill="#4e3f2b",
          font=(self.app.font(24, "bold")))
        self.tick_pleating()

    def tick_pleating(self) -> "None":
        if self.done or self.stage != 1:
            return
        period = 1.08 / self.speed_factor
        elapsed = time.perf_counter() - self.stage_started
        phase = min(1.0, elapsed / period)
        radius = 48 - 30 * phase
        (x, y) = self.pleat_points[self.pleat_index % 11]
        self.app.canvas.coords(self.pleat_ring, x - radius, y - radius, x + radius, y + radius)
        if phase >= 1.0:
            self.pleat_scores.append(1.0)
            self.next_pleat()
            return
        self.job = self.app.root.after(16, self.tick_pleating)

    def next_pleat(self) -> "None":
        self.app.canvas.itemconfig(self.pleat_dot_items[self.pleat_index % 11], fill=UI['bamboo'])
        self.pleat_index += 1
        self.stage_started = time.perf_counter()
        if self.pleat_index >= 22:
            average = sum(self.pleat_scores) / max(1, len(self.pleat_scores))
            self.scores.append(average)
            self.stage = 2
            self.render_stage()
            return
        if self.pleat_index == 11:
            self.render_pleating()  # 重画第二轮 12-22，保留前十一褶成绩
            return
        self.app.canvas.itemconfig((self.pleat_caption), text=("第%d褶" % (self.pleat_index + 1)))
        self.tick_pleating()

    def render_steaming(self) -> "None":
        self.base_screen("蒸汽进入金色火候时开笼")
        c = self.app.canvas
        cx, cy = WIDTH // 2, 335
        c.create_oval((cx - 170), (cy + 50), (cx + 170), (cy + 118), fill="#5a4029", outline="#c89d62", width=4)
        c.create_arc((cx - 170), (cy - 85), (cx + 170), (cy + 85), start=0, extent=180, style="arc", outline="#d6b37e", width=8)
        for offset in (-85, 0, 85):
            c.create_line((cx + offset), (cy - 90), (cx + offset - 16), (cy - 155), fill="#d9e4dd", width=5, smooth=True)

        self.steam_track_x = 315
        self.steam_track_y = 520
        self.steam_track_w = 650
        c.create_rectangle((self.steam_track_x), (self.steam_track_y), (self.steam_track_x + self.steam_track_w), (self.steam_track_y + 20), fill="#2b312d", outline="#8d928b")
        widen = self.craft_bonus + (14 if self.fire_up else 0)
        self.steam_zone_low = max(58, 72 - widen)
        self.steam_zone_high = min(96, 88 + widen)
        zone_start = self.steam_track_x + self.steam_track_w * self.steam_zone_low / 100
        zone_end = self.steam_track_x + self.steam_track_w * self.steam_zone_high / 100
        c.create_rectangle(zone_start, (self.steam_track_y), zone_end, (self.steam_track_y + 20), fill="#d1a44e", outline="")
        c.create_rectangle((self.steam_track_x + self.steam_track_w * 0.78),
          (self.steam_track_y - 2),
          (self.steam_track_x + self.steam_track_w * 0.83),
          (self.steam_track_y + 22),
          fill="#f2d58f",
          outline="")
        self.steam_value = 0.0
        self.direction = 1.0
        self.steam_pointer = c.create_polygon(0, 0, 0, 0, 0, 0, fill="#f2f0e9")
        self.tick_steaming()

    def tick_steaming(self) -> "None":
        if self.done or self.stage != 2:
            return
        self.steam_value += self.direction * 0.72 * self.speed_factor
        if self.steam_value >= 100:
            self.steam_value = 100
            self.direction = -1
        elif self.steam_value <= 0:
            self.steam_value = 0
            self.direction = 1
        x = self.steam_track_x + self.steam_track_w * self.steam_value / 100
        y = self.steam_track_y
        self.app.canvas.coords(self.steam_pointer, x - 10, y - 16, x + 10, y - 16, x, y - 2)
        self.job = self.app.root.after(16, self.tick_steaming)

    def action(self, _event: "Any"=None) -> "None":
        if self.done or self.result_ready:
            return
        self.stop()
        if self.stage == 0:
            x = self.track_x + self.track_w * self.pointer
            distance = abs(x - self.zone_center)
            if distance <= self.zone_w / 6:
                score = 3.0
            elif distance <= self.zone_w / 2:
                score = 2.0
            else:
                score = 1.0
            self.scores.append(score)
            self.stage = 1
            self.stage_started = time.perf_counter()
            self.render_stage()
        elif self.stage == 1:
            period = 1.08 / self.speed_factor
            phase = min(1.0, (time.perf_counter() - self.stage_started) / period)
            radius = 48 - 30 * phase
            distance = abs(radius - 18)
            perfect = 4.5 + self.craft_bonus * 0.6 + (6.0 if self.fire_up else 0.0)
            good = 11.0 + self.craft_bonus * 0.8 + (8.0 if self.fire_up else 0.0)
            score = 3.0 if distance <= perfect else 2.0 if distance <= good else 1.0
            self.pleat_scores.append(score)
            self.next_pleat()
        elif self.stage == 2:
            widen = self.craft_bonus * 0.4 + (5.0 if self.fire_up else 0.0)
            if 78 - widen <= self.steam_value <= 83 + widen:
                score = 3.0
            elif self.steam_zone_low <= self.steam_value <= self.steam_zone_high:
                score = 2.0
            else:
                score = 1.0
            self.scores.append(score)
            self.finish()

    def finish(self) -> "None":
        self.stop()
        self.done = True
        average = sum(self.scores) / max(1, len(self.scores))
        if self.node.get("tutorial"):
            if average < 2.0:
                average = 2.0
        quality = "惊艳" if average >= 2.52 else "合格" if average >= 1.72 else "普通"
        route = self.node.get("quality_routes", {}).get(quality, {})
        self.result_next = route.get("next", self.node.get("next", ""))
        self.app.apply_minigame_result((self.node), quality, average, (self.scores), replay=(self.replay))
        self.result_ready = True
        self.result_quality = quality
        self.result_average = average
        self.render_result(quality, average)

    def render_result(self, quality: "str", average: "float") -> "None":
        app = self.app
        app.clear_canvas()
        bg_key = self.node.get("game_config", {}).get("background", "food_craft")
        app.draw_background(bg_key, brightness=0.7)
        app.draw_scrim("heavy")
        color = {'惊艳':UI["gold_bright"],  '合格':UI["bamboo_bright"],  '普通':UI["paper_faint"]}[quality]
        app.canvas.create_text((WIDTH // 2), 142, text=(self.RESULT_TITLE), fill=(UI["paper_dim"]), font=(app.display_font(20, "bold")))
        app.canvas.create_text((WIDTH // 2), 238, text=quality, fill=color, font=(app.display_font(66, "bold")))
        app.draw_rule(470, 320, 810)
        app.draw_pleat_mark(602, 342)
        labels = self.SCORE_LABELS
        n_scores = len(self.scores)
        label_font_size = 11 if n_scores >= 4 else 13
        total_w = min(1000, n_scores * 200)
        start_x = (WIDTH - total_w) // 2
        spacing = total_w / max(1, n_scores)
        for (index, score) in enumerate(self.scores):
            x = int(start_x + spacing * (index + 0.5))
            app.canvas.create_text(x, 382, text=(labels[index]), fill=(UI["paper_dim"]), font=(app.font(label_font_size)), justify="center")
            app.canvas.create_text(x, 413, text=("●" * int(round(score))), fill=color, font=(app.font(17)))

        app.canvas.create_text((WIDTH // 2),
          462,
          anchor="n",
          text=(self.result_line(quality)),
          fill=(UI["paper"]),
          font=(app.font(14)),
          width=960,
          justify="center")
        app.canvas.create_text((WIDTH // 2),
          568,
          text="再试一次只精进手艺与蒸汽，不重复结算口碑。",
          fill=(UI["paper_faint"]),
          font=(app.font(12)))
        app.draw_button((WIDTH // 2 - 264), 600, 240, 52, "再 试 一 次", (self.app.replay_minigame), primary=False)
        app.draw_button((WIDTH // 2 + 24), 600, 240, 52, (self.RESULT_BUTTON), (self.continue_story), primary=True)

    def result_line(self, quality: "str") -> "str":
        if self.node.get("tutorial"):
            return {'惊艳':"爷爷没夸，只把下一块面剂放到了你手边。", 
             '合格':"爷爷托住蒸笼：手会记住，比嘴快。", 
             '普通':"爷爷替你补好最后一褶：第一笼不怕歪。"}[quality]
        return self.RESULT_LINES[quality]

    def continue_story(self) -> "None":
        self.result_ready = False
        self.app.mini_game = None
        self.app.mode = "story"
        self.app.goto(self.result_next)


class NoteSortMiniGame(MiniGame):
    TITLE = "湿纸条 · 拼回一句话"
    STAGE_NAMES = ('起句', '去向', '落款')
    SCORE_LABELS = STAGE_NAMES
    RESULT_TITLE = "残 句 复 原"
    RESULT_BUTTON = "收好湿纸条"
    RESULT_LINES = {'惊艳':"三片湿纸严丝合缝，墨迹重新连成一句完整的话。", 
     '合格':"残句虽然反复挪了几次，意思总算重新浮出水痕。", 
     '普通':"纸角越拼越软，好在最重要的三个词还认得出来。"}

    def __init__(self, app, node):
        super().__init__(app, node)
        config = node.get("game_config", {})
        self.TITLE = config.get("title", self.TITLE)
        self.STAGE_NAMES = tuple(config.get("stage_names", self.STAGE_NAMES))
        self.SCORE_LABELS = self.STAGE_NAMES
        self.RESULT_TITLE = config.get("result_title", self.RESULT_TITLE)
        self.RESULT_BUTTON = config.get("button", self.RESULT_BUTTON)
        self.RESULT_LINES = config.get("result_lines", self.RESULT_LINES)
        self.fragments = tuple(config.get("fragments", ('若老面断了', '去找记得', '城味的人')))
        self.fragment_order = tuple(config.get("fragment_order", (2, 0, 1)))
        self.used_fragments = set()
        self.step_misses = 0
        self.note_notice = ""

    def render_stage(self) -> "None":
        self.stop()
        self.base_screen("按原句顺序点击三片湿纸", show_action=False)
        c = self.app.canvas
        c.create_rectangle(110, 145, 1170, 565, fill="#d9c9a9", outline="#ead9b6", width=3)
        c.create_line(150, 270, 1130, 270, fill="#8d7a5d", dash=(5, 7), width=2)
        c.create_text(150, 178, anchor="nw", text="已经拼回", fill="#5c4c36", font=(self.app.font(13, "bold")))
        recovered = "  /  ".join((self.fragments[index] for index in range(self.stage))) or "还没有落下第一片"
        c.create_text(150, 214, anchor="nw", text=recovered, fill="#3c3326", font=(self.app.font(21, "bold")), width=940)
        n = len(self.fragment_order)
        if n <= 3:
            (btn_w, step, fs) = (300, 340, 18)
        else:
            (btn_w, step, fs) = (180, 200, 14)
        for (position, fragment_index) in enumerate(self.fragment_order):
            x = 145 + position * step
            disabled = fragment_index in self.used_fragments
            self.app.draw_button(x,
              335,
              btn_w,
              90,
              (self.fragments[fragment_index]),
              (lambda index=fragment_index: self.select_fragment(index)),
              primary=False,
              disabled=disabled,
              font_size=fs)

        if self.note_notice:
            c.create_text((WIDTH // 2), 500, text=(self.note_notice), fill="#8e3f34", font=(self.app.font(15, "bold")))

    def select_fragment(self, index: "int") -> "None":
        if self.done or self.result_ready or self.stage >= len(self.fragments):
            return
        if index != self.stage:
            self.step_misses += 1
            self.note_notice = "这片接不上当前墨迹，再看前后语意。"
            self.render_stage()
            return
        score = 3.0 if self.step_misses == 0 else 2.0 if self.step_misses == 1 else 1.0
        self.scores.append(score)
        self.used_fragments.add(index)
        self.stage += 1
        self.step_misses = 0
        self.note_notice = ""
        if self.stage >= len(self.fragments):
            self.finish()
        else:
            self.render_stage()

    def action(self, _event: "Any"=None) -> "None":
        if self.stage < len(self.fragments):
            self.select_fragment(self.stage)


class RushPackMiniGame(MiniGame):
    TITLE = "赶车单 · 七分钟配齐"
    STAGE_NAMES = ('先吃', '带走', '不误车')
    SCORE_LABELS = ('拣物', '装袋', '交付')
    RESULT_TITLE = "配 单 完 成"
    RESULT_BUTTON = "把纸袋递出去"
    RESULT_LINES = {'惊艳':"纸袋刚折好，公交进站声便从街口追了过来。", 
     '合格':"东西没有拿错，最后一道袋口折得稍微急了些。", 
     '普通':"手忙了一阵，好在出门前重新核对，没有把错单交出去。"}

    def __init__(self, app, node):
        super().__init__(app, node)
        route = app.state.get("rush_choice", "split_fresh")
        target_map = {'split_fresh':('现成热包 ×2', '冷藏生坯 ×2', '透气纸袋'), 
         'force_steam':('新笼热包 ×4', '透气纸袋', '热豆浆'), 
         'honest_wait':('现成热包 ×2', '下一班车号', '热豆浆')}
        self.pack_targets = target_map.get(route, target_map["split_fresh"])
        distractors = ["新笼热包 ×4","冷藏生坯 ×2","热豆浆","下一班车号","竹制餐具"]
        available = list(dict.fromkeys(list(self.pack_targets) + distractors))
        extras = [item for item in available if item not in self.pack_targets]
        random.shuffle(extras)
        self.pack_options = list(self.pack_targets) + extras[:3]
        random.shuffle(self.pack_options)
        self.pack_time_limit = 5.4 / self.speed_factor
        self.pack_timer_item = None

    def render_stage(self) -> "None":
        self.stop()
        self.stage_started = time.perf_counter()
        self.base_screen("看清小票，在倒计时结束前拣对物件", show_action=False)
        c = self.app.canvas
        c.create_rectangle(82, 150, 330, 545, fill="#e7d9bb", outline="#f4e7ca", width=3)
        c.create_text(112, 180, anchor="nw", text="赶车小票", fill="#51412f", font=(self.app.font(19, "bold")))
        c.create_line(112, 222, 300, 222, fill="#8a7656", dash=(4, 5))
        c.create_text(112, 250, anchor="nw", text="当前要取", fill="#756247", font=(self.app.font(12, "bold")))
        c.create_text(112, 286, anchor="nw", text=(self.pack_targets[self.stage]), fill="#2f281f", font=(self.app.font(20, "bold")), width=185)
        c.create_text(112, 435, anchor="nw", text=("剩余 %d / 3" % (3 - self.stage)), fill="#66543c", font=(self.app.font(14, "bold")))
        for (index, item) in enumerate(self.pack_options):
            x = 390 + index % 2 * 310
            y = 185 + index // 2 * 105
            self.app.draw_button(x, y, 278, 76, item, (lambda value=item: self.choose_pack_item(value)), font_size=16)

        c.create_rectangle(390, 535, 978, 551, fill="#2b312d", outline="#7d827c")
        self.pack_timer_item = c.create_rectangle(391, 536, 977, 550, fill="#d0a451", outline="")
        self.tick_pack_timer()

    def tick_pack_timer(self) -> "None":
        if self.done or self.result_ready or self.stage >= len(self.pack_targets):
            return
        elapsed = time.perf_counter() - self.stage_started
        ratio = max(0.0, 1.0 - elapsed / self.pack_time_limit)
        if self.pack_timer_item is not None:
            self.app.canvas.coords(self.pack_timer_item, 391, 536, 391 + 586 * ratio, 550)
        if ratio <= 0:
            self.choose_pack_item(None)
            return
        self.job = self.app.root.after(50, self.tick_pack_timer)

    def choose_pack_item(self, item: "Optional[str]") -> "None":
        if self.done or self.result_ready or self.stage >= len(self.pack_targets):
            return
        elapsed = time.perf_counter() - self.stage_started
        self.stop()
        if item == self.pack_targets[self.stage]:
            score = 3.0 if elapsed <= self.pack_time_limit * 0.58 else 2.0
        else:
            score = 1.0
        self.scores.append(score)
        self.stage += 1
        if self.stage >= len(self.pack_targets):
            self.finish()
        else:
            self.render_stage()

    def action(self, _event: "Any"=None) -> "None":
        pass


class PhotoLayoutMiniGame(MiniGame):
    TITLE = "第一口蒸汽 · 记住构图"
    STAGE_NAMES = ('看笼', '复位', '快门')
    SCORE_LABELS = ('落位', '手稳', '出片')
    RESULT_TITLE = "画 面 定 格"
    RESULT_BUTTON = "把照片交给唐果"
    RESULT_LINES = {'惊艳':"竹屉、晨光和白汽在快门里正好各有一寸位置。", 
     '合格':"构图差了半格，但第一口蒸汽仍在画面中央。", 
     '普通':"镜头忙着找位置，蒸汽先一步在玻璃上散开了。"}

    def __init__(self, app, node):
        super().__init__(app, node)
        choice = app.state.get("photo_choice", "frame_tradition")
        patterns = {'frame_tradition':{
          1, 4, 7}, 
         'flower_trial':{
          1, 3, 5}, 
         'no_photo':{
          0, 4, 8}}
        self.photo_target = set(patterns.get(choice, patterns["frame_tradition"]))
        self.photo_selected = set()
        self.photo_misses = 0
        self.photo_started = time.perf_counter()

    def render_stage(self) -> "None":
        self.stop()
        instruction = "记住三只包子的位置" if self.stage == 0 else "在竹屉里点回刚才的三个位置"
        self.base_screen(instruction, show_action=False)
        c = self.app.canvas
        c.create_oval(365, 145, 915, 565, fill="#705036", outline="#d7aa68", width=5)
        c.create_oval(390, 170, 890, 540, fill="#c99f67", outline="#ecd3a0", width=3)
        (start_x, start_y) = (448, 205)
        (cell_w, cell_h, gap) = (118, 86, 12)
        for index in range(9):
            col, row = index % 3, index // 3
            x1 = start_x + col * (cell_w + gap)
            y1 = start_y + row * (cell_h + gap)
            tag = "photo_cell_%d" % index
            active = index in (self.photo_target if self.stage == 0 else self.photo_selected)
            fill = "#e5c68b" if active else "#9a7449"
            c.create_rectangle(x1, y1, (x1 + cell_w), (y1 + cell_h), fill=fill, outline=("#f0d9aa" if active else "#b9905c"), width=2, tags=(tag,))
            if active:
                cx, cy = x1 + cell_w // 2, y1 + cell_h // 2
                c.create_oval((cx - 25), (cy - 25), (cx + 25), (cy + 25), fill="#ead8b5", outline="#fff1d1", width=2, tags=(tag,))
                c.create_line(cx, (cy - 15), cx, (cy + 15), fill="#9e7c52", width=2, tags=(tag,))
            if self.stage == 1:
                c.tag_bind(tag, "<Enter>", lambda _event: c.configure(cursor="hand2"))
                c.tag_bind(tag, "<Leave>", lambda _event: c.configure(cursor="arrow"))
                c.tag_bind(tag, "<Button-1>", lambda _event, value=index: self.toggle_photo_cell(value))

        if self.stage == 0:
            delay = max(900, int(1700 / self.speed_factor))
            self.job = self.app.root.after(delay, self.hide_photo_pattern)
        else:
            ready = len(self.photo_selected) == 3
            self.app.draw_button((WIDTH // 2 - 120), 646, 240, 48, ("按 下 快 门" if ready else "还差 %d 格" % (3 - len(self.photo_selected))), (self.action), primary=ready, disabled=(not ready))

    def hide_photo_pattern(self) -> "None":
        if self.stage != 0 or self.done:
            return
        self.stop()
        self.stage = 1
        self.photo_started = time.perf_counter()
        self.render_stage()

    def toggle_photo_cell(self, index: "int") -> "None":
        if self.stage != 1 or self.done:
            return
        if index in self.photo_selected:
            self.photo_selected.remove(index)
        elif len(self.photo_selected) < 3:
            self.photo_selected.add(index)
            if index not in self.photo_target:
                self.photo_misses += 1
        self.render_stage()

    def action(self, _event: "Any"=None) -> "None":
        if self.stage == 0:
            self.hide_photo_pattern()
            return
        if self.stage != 1 or len(self.photo_selected) != 3:
            return
        overlap = len(self.photo_selected & self.photo_target)
        layout_score = 3.0 if overlap == 3 else 2.0 if overlap == 2 else 1.0
        steady_score = 3.0 if self.photo_misses == 0 else 2.0 if self.photo_misses <= 2 else 1.0
        elapsed = time.perf_counter() - self.photo_started
        speed_limit = 7.0 / self.speed_factor
        speed_score = 3.0 if elapsed <= speed_limit else 2.0 if elapsed <= speed_limit * 1.7 else 1.0
        self.scores = [layout_score, steady_score, speed_score]
        self.stage = 2
        self.finish()


class TasteBalanceMiniGame(MiniGame):
    TITLE = "陈伯的老味道 · 三项定味"
    STAGE_NAMES = ('皮薄', '汤润', '咸鲜')
    SCORE_LABELS = STAGE_NAMES
    RESULT_TITLE = "口 味 落 定"
    RESULT_BUTTON = "请陈伯尝这一笼"
    RESULT_LINES = {'惊艳':"薄皮兜住汤，咸鲜没有抢走老面醒来的微甜。", 
     '合格':"三项大致站稳，离三十年的老味道只差半步。", 
     '普通':"一项压过了另外两项，差处清清楚楚留在舌尖。"}

    def __init__(self, app, node):
        super().__init__(app, node)
        choice = app.state.get("key_choice", "keep_recipe")
        targets = {'keep_recipe':[
          4, 4, 3], 
         'modernize':[
          4, 3, 2], 
         'discount':[
          3, 3, 3]}
        self.taste_targets = targets.get(choice, targets["keep_recipe"])
        self.taste_values = [2, 5, 1]

    def render_stage(self) -> "None":
        self.stop()
        self.base_screen("用 − / + 调整当前一项，再把味道定下来", show_action=False)
        c = self.app.canvas
        (track_x, track_w) = (390, 520)
        for (index, label) in enumerate(self.STAGE_NAMES):
            y = 205 + index * 105
            active = index == self.stage
            complete = index < self.stage
            c.create_text(260, y, anchor="w", text=label, fill=("#d8b86f" if active else "#d7d2c8"), font=(self.app.font(18, "bold")))
            c.create_rectangle(track_x, (y - 10), (track_x + track_w), (y + 10), fill="#2b312d", outline="#7f857e")
            target_x = track_x + (self.taste_targets[index] - 1) * track_w / 4
            c.create_rectangle((target_x - 22), (y - 13), (target_x + 22), (y + 13), fill="#c89f51", outline="")
            value_x = track_x + (self.taste_values[index] - 1) * track_w / 4
            c.create_oval((value_x - 14), (y - 14), (value_x + 14), (y + 14), fill="#e9e4d9" if (not complete) else "#94aa91", outline="#fff5df", width=2)
            c.create_text(960, y, anchor="w", text=(str(self.taste_values[index])), fill="#f0eadf", font=(self.app.font(17, "bold")))

        self.app.draw_button(440, 515, 130, 58, "−", (lambda: self.adjust_taste(-1)), font_size=25)
        self.app.draw_button(710, 515, 130, 58, "+", (lambda: self.adjust_taste(1)), font_size=25)
        self.app.draw_button((WIDTH // 2 - 120), 646, 240, 48, "定 下 这 一 项", (self.action), primary=True)

    def adjust_taste(self, delta: "int") -> "None":
        if self.done or self.stage >= len(self.taste_values):
            return
        self.taste_values[self.stage] = max(1, min(5, self.taste_values[self.stage] + delta))
        self.render_stage()

    def action(self, _event: "Any"=None) -> "None":
        if self.done or self.stage >= len(self.taste_values):
            return
        distance = abs(self.taste_values[self.stage] - self.taste_targets[self.stage])
        self.scores.append(3.0 if distance == 0 else 2.0 if distance == 1 else 1.0)
        self.stage += 1
        if self.stage >= len(self.taste_values):
            self.finish()
        else:
            self.render_stage()


class IngredientMatchMiniGame(MiniGame):
    """食材连连看：翻牌配对嵊州七味食材，配对成功显示文化知识。"""
    TITLE = "食材连连看 · 配对嵊州七味"
    STAGE_NAMES = ('肉·笋', '腐·虾', '菇·菜')
    SCORE_LABELS = ('第一轮', '第二轮', '第三轮')
    RESULT_TITLE = "七 味 配 齐"
    RESULT_BUTTON = "收 好 食 材 卡"
    RESULT_LINES = {'惊艳': "七张食材卡翻面定格，嵊州的味道在指尖连成了一串。",
     '合格': "几对翻错了面，但该记住的味道都记住了。",
     '普通': "手忙了一阵，好在该认识的食材都认识了。"}

    INGREDIENTS = {
        '猪肉': '嵊州土猪肉，肥瘦三七开，老面包子靠它出汤',
        '笋丁': '剡溪两岸春笋，脆嫩鲜甜，入馅提鲜',
        '豆腐': '嵊州豆腐包，嫩豆腐做馅，兜着一包汤',
        '虾仁': '曹娥江鲜虾，手剥虾仁，咬到一颗就是惊喜',
        '香菇': '崇仁古镇香菇，肉厚香浓，复水后更鲜',
        '梅干菜': '嵊州梅干菜，乌黑油亮，蒸出说不出的鲜',
        '青菜': '本地小青菜，脆嫩清甜，平衡肉馅的腻',
    }
    STAGE_PAIRS = [
        ['猪肉', '笋丁'],
        ['豆腐', '虾仁'],
        ['香菇', '梅干菜', '青菜'],
    ]

    def __init__(self, app, node):
        super().__init__(app, node)
        config = node.get("game_config", {})
        self.TITLE = config.get("title", self.TITLE)
        self.RESULT_TITLE = config.get("result_title", self.RESULT_TITLE)
        self.RESULT_BUTTON = config.get("button", self.RESULT_BUTTON)
        self.RESULT_LINES = config.get("result_lines", self.RESULT_LINES)
        self.cards = []
        self.flipped_indices = []
        self.stage_misses = 0
        self.feedback = ""
        self.busy = False
        self._flip_job = None
        self._init_stage_cards()

    def _init_stage_cards(self):
        pairs = self.STAGE_PAIRS[self.stage]
        names = []
        for name in pairs:
            names.extend([name, name])
        random.shuffle(names)
        self.cards = [{'name': n, 'flipped': False, 'matched': False} for n in names]
        self.flipped_indices = []
        self.stage_misses = 0
        self.feedback = ""
        self.busy = False
        if self._flip_job:
            try:
                self.app.root.after_cancel(self._flip_job)
            except tk.TclError:
                pass
            self._flip_job = None

    def render_stage(self):
        self.stop()
        pairs = self.STAGE_PAIRS[self.stage]
        instruction = "翻开两张相同的食材卡配对 · 本轮 %d 对" % len(pairs)
        self.base_screen("", show_action=False)
        c = self.app.canvas
        c.create_text(WIDTH // 2, 142, text=instruction,
            fill=(UI["paper_dim"]), font=(self.app.font(15)))
        n = len(self.cards)
        cols = min(n, 6)
        (card_w, card_h, gap) = (200, 150, 20)
        total_w = cols * card_w + (cols - 1) * gap
        start_x = (WIDTH - total_w) // 2
        start_y = 175
        for (i, card) in enumerate(self.cards):
            col = i % cols
            row = i // cols
            x = start_x + col * (card_w + gap)
            y = start_y + row * (card_h + gap)
            tag = "im_card_%d" % i
            if card['matched']:
                c.create_rectangle(x, y, x + card_w, y + card_h,
                    fill=(UI["bamboo_bright"]), outline=(UI["gold_dark"]), width=2, tags=(tag,))
                c.create_text(x + card_w // 2, y + 20, text=(card['name']),
                    fill=(UI["ink_deep"]), font=(self.app.font(15, "bold")), tags=(tag,))
                c.create_text(x + card_w // 2, y + 52, anchor="n", text=(self.INGREDIENTS.get(card['name'], '')),
                    fill=(UI["ink_deep"]), font=(self.app.font(10)), width=(card_w - 20),
                    justify="center", tags=(tag,))
            elif card['flipped']:
                c.create_rectangle(x, y, x + card_w, y + card_h,
                    fill=(UI["gold_bright"]), outline=(UI["gold_dark"]), width=2, tags=(tag,))
                c.create_text(x + card_w // 2, y + card_h // 2, text=(card['name']),
                    fill=(UI["ink_deep"]), font=(self.app.font(22, "bold")), tags=(tag,))
            else:
                c.create_rectangle(x + 4, y + 5, x + card_w + 4, y + card_h + 5,
                    fill=(UI["ink_deep"]), outline="", tags=(tag,))
                rect = c.create_rectangle(x, y, x + card_w, y + card_h,
                    fill=(UI["ink_panel"]), outline=(UI["gold_dark"]), width=2, tags=(tag,))
                c.create_rectangle(x, y, x + 5, y + card_h,
                    fill=(UI["vermilion"]), outline="", tags=(tag,))
                c.create_text(x + card_w // 2, y + card_h // 2, text="?",
                    fill=(UI["paper"]), font=(self.app.font(32, "bold")), tags=(tag,))
                if not self.busy:
                    c.tag_bind(tag, "<Enter>", lambda _e, r=rect: (c.itemconfig(r, fill=(UI["ink_raised"])), c.configure(cursor="hand2")))
                    c.tag_bind(tag, "<Leave>", lambda _e, r=rect: (c.itemconfig(r, fill=(UI["ink_panel"])), c.configure(cursor="arrow")))
                    c.tag_bind(tag, "<Button-1>", lambda _e, idx=i: self.flip_card(idx))

        if self.feedback:
            c.create_text(WIDTH // 2, 565, text=(self.feedback),
                fill=(UI["vermilion_hover"]), font=(self.app.font(16, "bold")), width=900)
        matched_count = sum((1 for c2 in self.cards if c2['matched'])) // 2
        total = len(self.STAGE_PAIRS[self.stage])
        c.create_text(WIDTH // 2, 598, text=("已配对 %d / %d" % (matched_count, total)),
            fill=(UI["paper_dim"]), font=(self.app.font(14)))

    def flip_card(self, idx):
        if self.done or self.result_ready or self.busy:
            return
        card = self.cards[idx]
        if card['flipped'] or card['matched']:
            return
        if len(self.flipped_indices) >= 2:
            return
        card['flipped'] = True
        self.flipped_indices.append(idx)
        self.feedback = ""
        if len(self.flipped_indices) == 2:
            self.busy = True
            self._check_match()
        if not self.done and not self.result_ready:
            self.render_stage()

    def _check_match(self):
        (i, j) = self.flipped_indices
        if self.cards[i]['name'] == self.cards[j]['name']:
            name = self.cards[i]['name']
            self.cards[i]['matched'] = True
            self.cards[j]['matched'] = True
            self.flipped_indices = []
            self.feedback = "配对！" + self.INGREDIENTS.get(name, '')
            self.busy = False
            if all((c['matched'] for c in self.cards)):
                score = 3.0 if self.stage_misses == 0 else 2.0 if self.stage_misses <= 2 else 1.0
                self.scores.append(score)
                self.stage += 1
                if self.stage >= len(self.STAGE_PAIRS):
                    self.finish()
                    return
                self._init_stage_cards()
        else:
            self.stage_misses += 1
            self.feedback = "不是同一种，再翻翻看。"
            self._flip_job = self.app.root.after(800, self._flip_back)

    def _flip_back(self):
        self._flip_job = None
        for idx in self.flipped_indices:
            self.cards[idx]['flipped'] = False
        self.flipped_indices = []
        self.busy = False
        self.render_stage()

    def action(self, _event=None):
        if self.done or self.result_ready or self.busy:
            return
        for (i, card) in enumerate(self.cards):
            if card['matched'] or card['flipped']:
                continue
            for j in range(i + 1, len(self.cards)):
                if self.cards[j]['name'] == card['name'] and not self.cards[j]['matched'] and not self.cards[j]['flipped']:
                    self.flip_card(i)
                    self.flip_card(j)
                    return


class TasteIDMiniGame(MiniGame):
    """辨味识香：通过感官描述猜嵊州小吃。"""
    TITLE = "辨味识香 · 猜嵊州味道"
    STAGE_NAMES = ('闻香', '辨味', '识料')
    SCORE_LABELS = STAGE_NAMES
    RESULT_TITLE = "味 道 认 全"
    RESULT_BUTTON = "记 下 这 些 味 道"
    RESULT_LINES = {'惊艳': "三道味道一猜就中，舌头比脑子还快。",
     '合格': "几道蒙对了，几道靠排除法，但都记住了。",
     '普通': "猜得不太准，好在最后都认识了。"}

    STAGES_DATA = [
        {'desc': '老面发酵的微酸里裹着一包热汤，咬破薄皮，汤汁先碰到嘴唇。',
         'options': ['嵊州小笼包', '杭州小笼', '上海生煎', '南京汤包'],
         'answer': '嵊州小笼包',
         'knowledge': '嵊州小笼包用老面发酵不加泡打粉，七褶收口，现包现蒸不隔夜。'},
        {'desc': '细如银丝，爽滑不烂，汤里卧着一颗嫩蛋，是剡溪人晨起的底味。',
         'options': ['嵊州榨面', '兰州拉面', '云南米线', '广东肠粉'],
         'answer': '嵊州榨面',
         'knowledge': '嵊州榨面纯手工榨制，细如银丝，爽滑不烂，是嵊州非遗小吃。'},
        {'desc': '嫩豆腐入馅，蒸出来兜着一包鲜汤，皮薄到能看见里头的白。',
         'options': ['嵊州豆腐包', '四川豆花', '客家酿豆腐', '日本豆腐'],
         'answer': '嵊州豆腐包',
         'knowledge': '嵊州豆腐包用嫩豆腐做馅，蒸出来兜着一包鲜汤，是嵊州特色小吃。'},
    ]

    def __init__(self, app, node):
        super().__init__(app, node)
        config = node.get("game_config", {})
        self.TITLE = config.get("title", self.TITLE)
        self.stage_tries = 0
        self.feedback = ""
        self.knowledge_log = []

    def render_stage(self):
        self.stop()
        data = self.STAGES_DATA[self.stage]
        self.base_screen("这道味道是哪一种？", show_action=False)
        c = self.app.canvas
        c.create_rectangle(110, 165, 1170, 305, fill="#d9c9a9", outline="#ead9b6", width=3, tags=("tid_desc",))
        c.create_text(WIDTH // 2, 235, text=(data['desc']),
            fill="#3c3326", font=(self.app.font(18)), width=1020, justify="center", tags=("tid_desc",))
        opts = data['options']
        (btn_w, btn_h, gap) = (250, 80, 20)
        total_w = len(opts) * btn_w + (len(opts) - 1) * gap
        start_x = (WIDTH - total_w) // 2
        for (i, opt) in enumerate(opts):
            x = start_x + i * (btn_w + gap)
            self.app.draw_button(x, 380, btn_w, btn_h, opt,
                lambda idx=i: self.select_option(idx), primary=False, font_size=14)
        if self.feedback:
            c.create_text(WIDTH // 2, 500, text=(self.feedback),
                fill=(UI["vermilion_hover"]), font=(self.app.font(16, "bold")))
        if self.stage_tries > 0 and self.feedback.startswith("不对"):
            c.create_text(WIDTH // 2, 545, text=("已试 %d 次，再想想" % self.stage_tries),
                fill=(UI["paper_faint"]), font=(self.app.font(13)))

    def select_option(self, idx):
        if self.done or self.result_ready or self.busy:
            return
        data = self.STAGES_DATA[self.stage]
        self.stage_tries += 1
        if data['options'][idx] == data['answer']:
            score = 3.0 if self.stage_tries == 1 else 2.0 if self.stage_tries == 2 else 1.0
            self.scores.append(score)
            self.knowledge_log.append(data['knowledge'])
            self.feedback = "对了！是「" + data['answer'] + "」"
            self.render_stage()
            self.stage += 1
            self.stage_tries = 0
            self.feedback = ""
            if self.stage >= len(self.STAGES_DATA):
                self.finish()
            else:
                self.render_stage()
        elif self.stage_tries >= 3:
            self.scores.append(1.0)
            self.knowledge_log.append(data['knowledge'])
            self.feedback = "答案是「" + data['answer'] + "」"
            self.render_stage()
            self.stage += 1
            self.stage_tries = 0
            self.feedback = ""
            if self.stage >= len(self.STAGES_DATA):
                self.finish()
            else:
                self.render_stage()
        else:
            self.feedback = "不对，再试试。"
            self.render_stage()

    def action(self, _event=None):
        if self.done or self.result_ready or self.busy:
            return
        data = self.STAGES_DATA[self.stage]
        correct_idx = data['options'].index(data['answer'])
        self.select_option(correct_idx)

    def render_result(self, quality, average):
        super().render_result(quality, average)
        c = self.app.canvas
        y = 530
        for (i, knowledge) in enumerate(self.knowledge_log):
            c.create_text(WIDTH // 2, y + i * 18, text=("· " + knowledge),
                fill=(UI["bamboo_bright"]), font=(self.app.font(11)), width=900, justify="center")


class CookingStepMiniGame(MiniGame):
    """首章五道工序：每一步有自己的动作、提示和成品反馈。"""
    SPECS = {
        'knead': ("和面 · 三次揉压", ('收拢', '揉压', '成团'), "收好面团"),
        'filling': ("调馅 · 依次入碗", ('主料', '调味', '拌香'), "收好馅料"),
        'wrapper': ("制皮 · 中间留骨边上留路", ('留骨', '薄边', '成皮'), "收好包子皮"),
        'pleat': ("包馅 · 收廿二褶", ('第一轮·1-11', '第二轮·12-22'), "收好这只包子"),
        'steam': ("蒸制 · 看汽掌火", ('起汽', '稳汽', '开笼'), "揭开这笼包子"),
    }
    WRAPPER_TASKS = (
        ("先给中间留骨：哪张皮能稳稳托住馅？", ("中心过薄", "中心稍厚", "整张过厚"), (1.0, 3.0, 2.0)),
        ("再给边上留路：怎样的边缘方便捏合？", ("边缘厚硬", "边缘稍薄", "边缘薄到透破"), (1.0, 3.0, 2.0)),
        ("最后检查整张皮：哪种厚薄能兼顾托馅和收口？", ("中厚边薄", "中薄边厚", "处处一样厚"), (3.0, 1.0, 2.0)),
    )

    def __init__(self, app, node):
        super().__init__(app, node)
        config = node.get('game_config', {})
        self.step = config.get('step', 'knead')
        if self.step not in self.SPECS:
            raise ValueError("Unknown cooking step: %s" % self.step)
        title, stages, button = self.SPECS[self.step]
        self.TITLE = config.get('title', title)
        configured_stages = config.get('stage_names', stages)
        self.STAGE_NAMES = tuple(configured_stages) if len(configured_stages) == len(stages) else stages
        self.SCORE_LABELS = stages
        self.RESULT_TITLE = config.get('result_title', '这 道 工 序 完 成')
        self.RESULT_BUTTON = config.get('button', button)
        self.RESULT_LINES = {
            '惊艳': '手上的分寸稳了，这一步留下了自己的手感。',
            '合格': '大致做稳了，下一次还能再细一些。',
            '普通': '这次有些生疏，记住刚才的差处，下次再试。',
        }
        self.RESULT_LINES.update(config.get('result_lines', {}))
        self.feedback = ''
        self.ingredient_choices = []
        self.step_pointer = 0.05
        self.step_direction = 1.0

    def render_stage(self):
        self.stop()
        if self.step in ('knead', 'steam'):
            self._render_timing_step()
        elif self.step == 'filling':
            self._render_filling()
        elif self.step == 'wrapper':
            self._render_wrapper()
        else:
            self._render_cooking_pleats()

    def _draw_feedback(self):
        if self.feedback:
            self.app.canvas.create_text(WIDTH // 2, 566, text=self.feedback,
                fill=UI['gold_bright'], font=self.app.font(14), width=1000, justify='center')

    def _render_timing_step(self):
        knead = self.step == 'knead'
        instruction = '看力度进入金色区域时揉压 · 鼠标或空格，共三次' if knead else '看蒸汽进入金色区域时掌火 · 鼠标或空格，共三次'
        self.base_screen(instruction, button_label='揉 压 面 团' if knead else ('开 笼' if self.stage == 2 else '调 整 火 候'))
        c = self.app.canvas
        c.create_text(WIDTH // 2, 170, text=('力度要匀，轻重适中' if knead else '起汽后稳住火候，最后趁汽开笼'),
            fill=UI['paper'], font=self.app.font(19, 'bold'))
        if knead:
            c.create_oval(465, 230, 815, 395, fill='#dcc59c', outline='#f4e3be', width=3)
            c.create_text(WIDTH // 2, 312, text='面团 · 第 %d 次揉压' % (self.stage + 1),
                fill='#4e3f2b', font=self.app.font(19, 'bold'))
        else:
            c.create_oval(450, 300, 830, 406, fill='#705036', outline='#d7aa68', width=4)
            c.create_arc(450, 230, 830, 390, start=0, extent=180, style='arc', outline='#d7aa68', width=6)
            for x in (560, 640, 720):
                c.create_line(x, 294, x - 12, 225, fill=UI['paper'], width=4, smooth=True)
        self.step_track_x, self.step_track_w, self.step_track_y = 320, 640, 480
        center = (0.45, 0.55, 0.5)[self.stage] if knead else (0.58, 0.7, 0.8)[self.stage]
        half_width = 0.12 if self.app.state.get('assist_mode', True) else 0.085
        self.step_zone = (center - half_width, center + half_width)
        c.create_rectangle(320, 480, 960, 500, fill=UI['ink_raised'], outline=UI['gold_dark'])
        c.create_rectangle(320 + 640 * self.step_zone[0], 480, 320 + 640 * self.step_zone[1], 500,
            fill=UI['gold'], outline='')
        self.step_pointer_item = c.create_polygon(0, 0, 0, 0, 0, 0, fill=UI['paper'])
        self.step_pointer, self.step_direction = 0.05, 1.0
        self._draw_feedback()
        self._tick_cooking_timing()

    def _tick_cooking_timing(self):
        if self.done or self.result_ready:
            return
        self.step_pointer += self.step_direction * 0.011 * self.speed_factor
        if self.step_pointer >= 1.0:
            self.step_pointer, self.step_direction = 1.0, -1.0
        elif self.step_pointer <= 0.0:
            self.step_pointer, self.step_direction = 0.0, 1.0
        x = self.step_track_x + self.step_track_w * self.step_pointer
        y = self.step_track_y
        self.app.canvas.coords(self.step_pointer_item, x - 9, y - 17, x + 9, y - 17, x, y - 2)
        self.job = self.app.root.after(16, self._tick_cooking_timing)

    def _render_filling(self):
        instructions = ('先把主料放入碗中', '再加入调味料，顺一个方向拌匀', '最后加入葱花，留住香气')
        self.base_screen('点击食材依次入碗 · 每次选择都会留下反馈', show_action=False)
        c = self.app.canvas
        c.create_text(WIDTH // 2, 175, text=instructions[self.stage], fill=UI['paper'], font=self.app.font(21, 'bold'))
        c.create_oval(440, 250, 840, 380, fill='#d9c9a9', outline='#f4e3be', width=3)
        c.create_text(WIDTH // 2, 310, text=' → '.join(self.ingredient_choices) or '空碗',
            fill='#4e3f2b', font=self.app.font(17, 'bold'), width=350)
        for index, label in enumerate(('猪肉', '调味料', '葱花')):
            self.app.draw_button(220 + index * 290, 440, 260, 76, label,
                lambda value=index: self.choose_cooking_option(value), font_size=19)
        self._draw_feedback()

    def _render_wrapper(self):
        prompt, labels, scores = self.WRAPPER_TASKS[self.stage]
        self.base_screen('观察厚薄后选择 · 选择会改变这张皮的评分', show_action=False)
        c = self.app.canvas
        c.create_text(WIDTH // 2, 175, text=prompt, fill=UI['paper'], font=self.app.font(21, 'bold'), width=1050)
        for index, label in enumerate(labels):
            x = 220 + index * 290
            # 皮的截面图：中间与两边厚度直接可见。
            if self.stage == 0:
                center, edge = ((3, 8), (18, 6), (24, 22))[index]
            elif self.stage == 1:
                center, edge = ((18, 22), (18, 6), (18, 1))[index]
            else:
                center, edge = ((18, 6), (3, 20), (14, 14))[index]
            c.create_polygon(x + 20, 320 - edge, x + 130, 320 - center, x + 240, 320 - edge,
                x + 240, 320 + edge, x + 130, 320 + center, x + 20, 320 + edge,
                fill='#dcc59c', outline='#f4e3be', width=2)
            self.app.draw_button(x, 440, 260, 76, label,
                lambda value=index: self.choose_cooking_option(value), font_size=17)
        self._draw_feedback()

    def _render_cooking_pleats(self):
        self.stage = 0 if self.pleat_index < 11 else 1
        self.base_screen('金圈收紧到褶点时落手 · 鼠标或空格，共二十二褶', button_label='捏 下 这 一 褶')
        c = self.app.canvas
        cx, cy = WIDTH // 2, 330
        c.create_oval(cx - 145, cy - 145, cx + 145, cy + 145, fill='#ddc9a6', outline='#f3e7cc', width=3)
        self.pleat_points = []
        for index in range(11):
            angle = -math.pi / 2 + index * math.tau / 11
            x, y = cx + math.cos(angle) * 100, cy + math.sin(angle) * 100
            self.pleat_points.append((x, y))
            c.create_oval(x - 15, y - 15, x + 15, y + 15, fill='#7c6d54', outline='#ead6aa', width=2)
            c.create_text(x, y, text=str(self.stage * 11 + index + 1), fill='#f4ebd8', font=self.app.font(11, 'bold'))
        c.create_text(cx, cy, text='第 %d / 22 褶' % (self.pleat_index + 1), fill='#4e3f2b', font=self.app.font(23, 'bold'))
        self.pleat_ring = c.create_oval(0, 0, 0, 0, outline=UI['gold_bright'], width=4)
        self.stage_started = time.perf_counter()
        self._draw_feedback()
        self._tick_cooking_pleats()

    def _tick_cooking_pleats(self):
        if self.done or self.result_ready or self.pleat_index >= 22:
            return
        phase = min(1.0, (time.perf_counter() - self.stage_started) / (1.08 / self.speed_factor))
        radius = 48 - 30 * phase
        x, y = self.pleat_points[self.pleat_index % 11]
        self.app.canvas.coords(self.pleat_ring, x - radius, y - radius, x + radius, y + radius)
        if phase >= 1.0:
            self._record_cooking_pleat(1.0)
            return
        self.job = self.app.root.after(16, self._tick_cooking_pleats)

    def _record_cooking_pleat(self, score):
        self.stop()
        self.pleat_scores.append(score)
        self.pleat_index += 1
        self.feedback = '这一褶手稳了。' if score == 3.0 else '这一褶合住了，再稳一些。' if score == 2.0 else '这一褶有些松，下一褶留心金圈。'
        if self.pleat_index >= 22:
            self.scores = [sum(self.pleat_scores[:11]) / 11, sum(self.pleat_scores[11:]) / 11]
            self.finish()
        else:
            self.render_stage()

    def choose_cooking_option(self, index):
        if self.done or self.result_ready or index not in (0, 1, 2):
            return
        if self.step == 'filling':
            label = ('猪肉', '调味料', '葱花')[index]
            self.ingredient_choices.append(label)
            score = 3.0 if index == self.stage else 1.0
            self.feedback = ('入碗顺序稳妥，接着拌匀。' if score == 3.0 else '顺序有些急；主料、调味、葱花，下次记住。')
        elif self.step == 'wrapper':
            score = self.WRAPPER_TASKS[self.stage][2][index]
            self.feedback = ('中间托馅，边缘好收口。' if score == 3.0 else '还能成形，但厚薄的分寸要再留心。' if score == 2.0 else '这里容易破皮或收不拢，看看截面的厚薄。')
        else:
            return
        self.scores.append(score)
        self.stage += 1
        if self.stage >= 3:
            self.finish()
        else:
            self.render_stage()

    def action(self, _event=None):
        if self.done or self.result_ready:
            return
        if self.step == 'pleat':
            phase = min(1.0, (time.perf_counter() - self.stage_started) / (1.08 / self.speed_factor))
            distance = 30 * (1.0 - phase)
            self._record_cooking_pleat(3.0 if distance <= 5 else 2.0 if distance <= 12 else 1.0)
        elif self.step in ('knead', 'steam'):
            self.stop()
            low, high = self.step_zone
            center = (low + high) / 2
            score = 3.0 if abs(self.step_pointer - center) <= (high - low) / 4 else 2.0 if low <= self.step_pointer <= high else 1.0
            self.scores.append(score)
            if self.step == 'knead':
                self.feedback = '揉压力度正好，面团渐渐匀了。' if score == 3.0 else '揉压基本均匀。' if score == 2.0 else ('力度偏轻，面团还没揉开。' if self.step_pointer < low else '力度偏重，下一次放轻一些。')
            else:
                self.feedback = '汽稳火匀，火候落住了。' if score == 3.0 else '火候大致合适。' if score == 2.0 else ('蒸汽还不够，再耐心一点。' if self.step_pointer < low else '汽太急了，下一次早些掌火。')
            self.stage += 1
            if self.stage >= 3:
                self.finish()
            else:
                self.render_stage()
        # 选择类工序由真实食材/厚薄按钮确认，不用空格自动代选。


MINIGAME_TYPES = {
  'craft': MiniGame,
  'cooking_step': CookingStepMiniGame,
  'note_sort': NoteSortMiniGame,
  'rush_pack': RushPackMiniGame,
  'photo_layout': PhotoLayoutMiniGame,
  'taste_balance': TasteBalanceMiniGame,
  'ingredient_match': IngredientMatchMiniGame,
  'taste_id': TasteIDMiniGame}

class GameApp:

    def __init__(self, root, base_dir, save_dir=None, start_mode="menu"):
        self.root = root
        self.base_dir = base_dir
        self.assets_dir = base_dir / "assets" / "backgrounds"
        self.portraits_dir = base_dir / "assets" / "portraits"
        self.save_manager = SaveManager(save_dir or base_dir / "saves")
        self.root.title("嵊笼乡：剡城寻味")
        self.root.geometry("%dx%d" % (WIDTH, HEIGHT))
        self.root.minsize(WIDTH // 2, HEIGHT // 2)
        self.root.resizable(True, True)
        self.root.configure(bg=(UI["ink"]))
        self.is_fullscreen = True
        self.root.attributes("-fullscreen", True)
        self.canvas = ScaledCanvas(root,
          WIDTH,
          HEIGHT,
          bg=(UI["ink_deep"]),
          highlightthickness=0,
          cursor="arrow")
        self.canvas.pack(fill="both", expand=True)
        self.font_family = self.pick_font()
        self.display_font_family = self.pick_display_font()
        self.image_cache = {}
        self.portrait_cache = {}
        self.photo_cache = {}
        self.font_cache = {}
        self.scale = 1.0
        self.button_counter = 0
        self.mode = "menu"
        self.demo_mode = False
        self.start_mode = start_mode
        self.overlay = None
        self.state = copy.deepcopy(DEFAULT_STATE)
        self.rollback_stack = []
        self.history = []
        self.current_node = None
        self.current_node_id = ""
        self.mini_game = None
        self.confrontation_notice = {}
        self.confrontation_evidence_pages = {}
        self.codex_tab = "characters"
        self.codex_page = 0
        self.gallery_tab = "backgrounds"
        self.gallery_page = 0
        self.gallery_zoom = None  # 缩放查看模式时保存 (filename, is_portrait)
        self.type_job = None
        self.auto_job = None
        self.typing = False
        self.full_text = ""
        self.text_item = None
        self.text_index = 0
        self.auto_mode = False
        self.skip_mode = False
        self.auto_delay = 1700
        # BGM 主题音乐
        self.bgm_enabled = True
        self.bgm_path = str(base_dir / "assets" / "bgm_theme.wav")
        self._bgm_playing = False
        self.root.bind("<space>", self.on_advance_key)
        self.root.bind("<Return>", self.on_advance_key)
        self.root.bind("<Escape>", self.on_escape)
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Configure>", self._on_window_resize)
        self._resize_job = None
        self.root.bind("<Control-z>", lambda _event: self.rollback())
        self.root.bind("<Key-s>", lambda _event: self.show_save_overlay(False) if self.mode in ('story', 'menu') else None)
        self.root.bind("<Key-l>", lambda _event: self.show_save_overlay(True) if self.mode in ('story', 'menu') else None)
        self.root.bind("<Key-c>", lambda _event: self.show_codex())
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.preload_images()
        self.preload_portraits()
        # M1 hook #1：构造小笼包宠物助手（M1 仅渲染/拖拽/tick；M2 起接入对话框+智谱GLM）
        try:
            from pet import PetAssistant
            self.pet = PetAssistant(self)
        except Exception:
            self.pet = None
        # M2-M4 hook：构造宠物系统配套组件（config/worker/brain/dialog）
        self.pet_config = None
        self.pet_worker = None
        self.pet_brain = None
        self.pet_dialog = None
        try:
            from pet.pet_config import PetConfig
            from pet.pet_threads import Worker
            from pet.pet_brain import PetBrain
            from pet import PetDialog
            self.pet_config = PetConfig(self.save_manager.root)
            self.pet_worker = Worker()
            self.pet_brain = PetBrain(self.pet_config)
            self.pet_dialog = PetDialog(self)
            # 启动 worker 轮询（轻量，启动后 idle 等任务）
            try:
                self.pet_worker.start()
                self.root.after(150, lambda: self.pet_worker.poll(self.root, 100))
            except Exception as _e:
                import traceback as _tb
                _tb.print_exc()
        except Exception as _e:
            import traceback as _tb
            _tb.print_exc()
        # 笼宝对话框快捷键 Q（避免与 Key-c/Key-l 等冲突）
        try:
            self.root.bind("<Key-q>", lambda _event: self._toggle_pet_dialog() if self.mode == "story" and self.overlay is None else None)
        except Exception:
            pass
        self.show_main_menu()
        if self.start_mode == "chapter1_demo":
            self.start_chapter1_demo()

    def _enter_fullscreen_on_start(self) -> "None":
        """进入剧情时才切换全屏，主菜单保持窗口模式。"""
        if self.is_fullscreen:
            return
        try:
            self.is_fullscreen = True
            self.root.attributes("-fullscreen", True)
            self.root.update_idletasks()
            self.canvas.refresh_viewport()
            self.scale = self.canvas.scale_factor
            self.font_cache.clear()
            self.redraw_current_view()
        except Exception:
            pass

    def pick_font(self, size=None, weight="normal"):
        if size is None:
            return "Microsoft YaHei UI"
        return self.font_cache.setdefault((size, weight, self.scale), tk.font.Font(family="Microsoft YaHei UI", size=max(6, int(size * self.scale)), weight=weight))

    def pick_display_font(self, size=None, weight="normal"):
        if size is None:
            return "SimSun"
        scale = self.scale
        if size >= 18 and weight == "bold":
            scale = scale * 0.96
        return self.font_cache.setdefault(("d"+str(size), weight, self.scale), tk.font.Font(family="SimSun", size=max(6, int(size * scale)), weight=weight))

    def font(self, size: "int", weight: "str"='normal', family: "str"=None) -> "tuple":
        return (
         family or self.font_family, size, weight)

    def display_font(self, size: "int", weight: "str"='normal', family: "str"=None) -> "tuple":
        return (
         family or self.display_font_family, size, weight)

    def preload_images(self) -> "None":
        background_files = {key: key + ".png" for key in ('shop_interior', 'shop_exterior',
                                                          'street', 'shop_window',
                                                          'food_craft', 'old_house',
                                                          'city_apartment', 'bamboo_workshop',
                                                          'ch2_old_street_arch', 'ch2_title_card',
                                                          'old_warehouse', 'opera_stage',
                                                          'riverside_wharf', 'steamer_marking',
                                                          'tea_house', 'umbrella_shop',
                                                          'chapter1_01_steamer',
                                                          'chapter1_02_grandpa_xiaoman',
                                                          'chapter1_03_xiaoman_open_shop',
                                                          'xiaohe9')}
        background_files.update(BACKGROUND_VARIANTS)
        # 兜底：把 backgrounds/ 目录下所有未被显式列出的 PNG 也加载进 image_cache，
        # 这样即便后续扩展剧情节点直接用文件名作 key，也能渲染。
        if self.assets_dir.is_dir():
            for path in self.assets_dir.glob("*.png"):
                background_files.setdefault(path.stem, path.name)
        for (key, filename) in background_files.items():
            candidates = (
             self.assets_dir / filename, self.portraits_dir / filename)
            path = next((candidate for candidate in candidates if candidate.exists()), None)
            if path:
                with Image.open(str(path)) as source:
                    image = ImageOps.fit((source.convert("RGB")), (WIDTH, HEIGHT), method=RESAMPLE, centering=(0.5,
                                                                                                               0.5))
                self.image_cache[key] = image

    def preload_portraits(self) -> "None":
        """Load PNG art once; scaled PhotoImages are created only for the active viewport."""
        if not self.portraits_dir.is_dir():
            print(f"[PRELOAD] portraits dir not found: {self.portraits_dir}")
            return
        count = 0
        for path in self.portraits_dir.glob("*.png"):
            with Image.open(str(path)) as source:
                self.portrait_cache[path.name] = source.convert("RGBA")
                count += 1
        print(f"[PRELOAD] Loaded {count} portrait images")

    def portrait_filename(self, portrait: "str", emotion: "str") -> "Optional[str]":
        variants = PORTRAIT_VARIANTS.get(portrait)
        if not variants:
            print(f"[PORTRAIT_FN] No variants for '{portrait}'")
            return
        if emotion and emotion in variants:
            return variants[emotion]
        default = variants.get("_default")
        if not default:
            print(f"[PORTRAIT_FN] No _default for '{portrait}' (emotion='{emotion}')")
        return default

    def asset_photo(self, filename, logical_width, logical_height):
        source = self.portrait_cache.get(filename)
        if source is None:
            print(f"[ASSET] MISSING: {filename} not in portrait_cache (cache has {len(self.portrait_cache)} entries)")
            return
        target_size = (max(1, int(round(logical_width * self.canvas.scale_factor))),
                       max(1, int(round(logical_height * self.canvas.scale_factor))))
        cache_key = "art:%s:%dx%d" % (filename, target_size[0], target_size[1])
        photo = self.photo_cache.get(cache_key)
        if photo is None:
            scale = min(target_size[0] / source.width, target_size[1] / source.height)
            rendered = source.resize((
             max(1, int(round(source.width * scale))), max(1, int(round(source.height * scale)))), RESAMPLE)
            photo = ImageTk.PhotoImage(rendered)
            self.photo_cache[cache_key] = photo
            print(f"[ASSET] Created photo: {filename} src={source.size} target={target_size} scale={scale:.3f}")
        return photo

    def draw_art(self, filename, x, y, width, height, anchor='s'):
        photo = self.asset_photo(filename, width, height)
        if photo is not None:
            self.canvas.create_image(x, y, anchor=anchor, image=photo)

    def clear_canvas(self) -> "None":
        self.cancel_jobs()
        self.canvas.refresh_viewport()
        self.canvas.delete("all")
        self.button_counter = 0

    def cancel_jobs(self) -> "None":
        for job_name in ('type_job', 'auto_job'):
            job = getattr(self, job_name, None)
            if job:
                try:
                    self.root.after_cancel(job)
                except tk.TclError:
                    pass
                else:
                    setattr(self, job_name, None)

    def draw_background(self, key: "str", brightness: "float"=1.0) -> "None":
        render_key = key
        image = self.image_cache.get(render_key)
        if image is None:
            if key in BACKGROUND_FALLBACKS:
                render_key = BACKGROUND_FALLBACKS[key]
                image = self.image_cache.get(render_key)
        if image is None:
            self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=(UI["ink_panel"]), outline="")
            return
        target_size = (WIDTH, HEIGHT)
        try:
            target_size = self.canvas.content_size()
        except Exception:
            pass
        cache_key = "%s:%.2f:%dx%d" % (render_key, brightness, target_size[0], target_size[1])
        photo = self.photo_cache.get(cache_key)
        if photo is None:
            try:
                rendered = ImageEnhance.Brightness(image).enhance(brightness) if brightness != 1.0 else image
                if rendered.size != target_size:
                    rendered = rendered.resize(target_size, RESAMPLE)
                photo = ImageTk.PhotoImage(rendered)
                self.photo_cache[cache_key] = photo
            except Exception:
                self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=(UI["ink_panel"]), outline="")
                return
        if photo is not None:
            self.canvas.create_image(0, 0, anchor="nw", image=photo)
        else:
            self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=(UI["ink_panel"]), outline="")

    def draw_scrim(self, strength: "str"='medium', tags: "Any"=()) -> "None":
        stipple = {'light':"gray25", 
         'medium':"gray50",  'heavy':"gray75"}.get(strength, "gray50")
        self.canvas.create_rectangle(0,
          0,
          WIDTH,
          HEIGHT,
          fill=(UI["ink_deep"]),
          stipple=stipple,
          outline="",
          tags=tags)

    def draw_panel(self, x1, y1, x2, y2, tags=()):
        self.canvas.create_rectangle((x1 + 5), (y1 + 6), (x2 + 5), (y2 + 6), fill=(UI["ink_deep"]), outline="", tags=tags)
        self.canvas.create_rectangle(x1,
          y1,
          x2,
          y2,
          fill=(UI["ink_panel"]),
          outline=(UI["gold_dark"]),
          width=2,
          tags=tags)
        self.canvas.create_rectangle((x1 + 6),
          (y1 + 6),
          (x2 - 6),
          (y2 - 6),
          outline="#383629",
          width=1,
          tags=tags)

    def draw_rule(self, x1, y, x2, tags=()):
        self.canvas.create_rectangle(x1, (y - 3), (x1 + 7), (y + 4), fill=(UI["vermilion"]), outline="", tags=tags)
        self.canvas.create_line((x1 + 16), y, x2, y, fill=(UI["gold_dark"]), width=1, tags=tags)

    def draw_pleat_mark(self, x, y, tags=()):
        for index in range(7):
            height = 5 + index % 3 * 2
            self.canvas.create_line((x + index * 11),
              y,
              (x + index * 11),
              (y - height),
              fill=(UI["gold"]),
              width=2,
              tags=tags)

    def draw_screen_title(self, title, kicker='', x=90, y=54):
        if kicker:
            self.canvas.create_text(x,
              y,
              anchor="nw",
              text=kicker,
              fill=(UI["gold"]),
              font=(self.font(11, "bold")))
            title_y = y + 68
        else:
            title_y = y
        self.canvas.create_text(x,
          title_y,
          anchor="nw",
          text=title,
          fill=(UI["paper"]),
          font=(self.display_font(24, "bold")))

    def draw_overlay_base(self, title, background, kicker=''):
        self.clear_canvas()
        self.draw_background(background, brightness=0.42)
        self.draw_scrim("heavy")
        self.draw_screen_title(title, kicker)

    def draw_button(self, x, y, width, height, label, command, primary=False, danger=False, disabled=False, font_size=15, text_padding=22, compact=False, font_family=None):
        self.button_counter += 1
        tag = "button_%d" % self.button_counter
        if disabled:
            fill, outline, text_color = UI["ink_raised"], UI["disabled"], "#70736b"
        elif danger:
            (fill, outline, text_color) = ('#321d19', '#9f5a4e', '#ead6ce')
        elif primary:
            fill, outline, text_color = UI["vermilion"], UI["gold_bright"], UI["paper"]
        else:
            fill, outline, text_color = UI["ink_panel"], UI["gold_dark"], UI["paper"]
        if not compact:
            self.canvas.create_rectangle((x + 4),
              (y + 5),
              (x + width + 4),
              (y + height + 5),
              fill=(UI["ink_deep"]),
              outline="",
              tags=(
             tag,))
        rect = self.canvas.create_rectangle(x,
          y,
          (x + width),
          (y + height),
          fill=fill,
          outline=outline,
          width=(1 if compact else 2),
          tags=(
         tag,))
        if not compact:
            accent = UI["disabled"] if disabled else UI["vermilion"] if primary else UI["bamboo"]
            self.canvas.create_rectangle(x, y, (x + 5), (y + height), fill=accent, outline="", tags=(tag,))
            self.canvas.create_line((x + 12),
              (y + 6),
              (x + width - 8),
              (y + 6),
              fill="#4b4535",
              width=1,
              tags=(
             tag,))
        self.canvas.create_text((x + width // 2),
          (y + height // 2),
          text=label,
          fill=text_color,
          font=(self.font(font_size, "bold", font_family)),
          width=(width - text_padding),
          justify="center",
          tags=(
         tag,))
        if not disabled:
            normal_fill = fill
            normal_outline = outline
            hover_fill = UI["danger"] if danger else UI["vermilion_hover"] if primary else UI["ink_raised"]

            def enter(_event):
                self.canvas.itemconfig(rect, fill=hover_fill, outline=(UI["gold_bright"]))
                self.canvas.configure(cursor="hand2")

            def leave(_event):
                self.canvas.itemconfig(rect, fill=normal_fill, outline=normal_outline)
                self.canvas.configure(cursor="arrow")

            self.canvas.tag_bind(tag, "<Enter>", enter)
            self.canvas.tag_bind(tag, "<Leave>", leave)
            self.canvas.tag_bind(tag, "<Button-1>", lambda _event: command())
        return tag

    def draw_choice_button(self, x, y, width, height, label, note, command, primary=False, font_family=None):
        self.button_counter += 1
        tag = "choice_%d" % self.button_counter
        fill = "#281a17" if primary else UI["ink_panel"]
        outline = UI["gold"] if primary else UI["gold_dark"]
        self.canvas.create_rectangle((x + 5), (y + 6), (x + width + 5), (y + height + 6), fill=(UI["ink_deep"]), outline="", tags=(tag,))
        rect = self.canvas.create_rectangle(x, y, (x + width), (y + height), fill=fill, outline=outline, width=2, tags=(tag,))
        accent = UI["vermilion"] if primary else UI["bamboo"]
        self.canvas.create_rectangle(x, y, (x + 7), (y + height), fill=accent, outline="", tags=(tag,))
        label_y = y + 14 if note else y + height // 2
        self.canvas.create_text((x + 28),
          label_y,
          anchor=("nw" if note else "w"),
          text=label,
          fill=(UI["paper"]),
          font=(self.font(16, "bold", font_family)),
          width=(width - 56),
          tags=(
         tag,))
        if note:
            self.canvas.create_text((x + 28),
              (y + (56 if height >= 90 else 54)),
              anchor="nw",
              text=note,
              fill=(UI["paper_faint"]),
              font=(self.font(11 if height >= 90 else 10, family=font_family)),
              width=(width - 56),
              tags=(
             tag,))

        def enter(_event):
            self.canvas.itemconfig(rect, fill=(UI["ink_raised"]), outline=(UI["gold_bright"]))
            self.canvas.configure(cursor="hand2")

        def leave(_event):
            self.canvas.itemconfig(rect, fill=fill, outline=outline)
            self.canvas.configure(cursor="arrow")

        self.canvas.tag_bind(tag, "<Enter>", enter)
        self.canvas.tag_bind(tag, "<Leave>", leave)
        self.canvas.tag_bind(tag, "<Button-1>", lambda _event: command())
        return tag

    def draw_toggle(self, x, y, enabled, command):
        self.button_counter += 1
        tag = "toggle_%d" % self.button_counter
        track = self.canvas.create_rectangle(x,
          y,
          (x + 62),
          (y + 34),
          fill=(UI["vermilion"] if enabled else UI["ink_deep"]),
          outline=(UI["gold"] if enabled else UI["gold_dark"]),
          width=2,
          tags=(
         tag,))
        knob_x = x + 45 if enabled else x + 17
        self.canvas.create_oval((knob_x - 10),
          (y + 7),
          (knob_x + 10),
          (y + 27),
          fill=(UI["paper"] if enabled else UI["ash"]),
          outline=(UI["gold_bright"] if enabled else UI["disabled"]),
          width=1,
          tags=(
         tag,))
        self.canvas.create_text((x + 82),
          (y + 17),
          anchor="w",
          text=("开启" if enabled else "关闭"),
          fill=(UI["gold_bright"] if enabled else UI["paper_dim"]),
          font=(self.font(14, "bold")),
          tags=(
         tag,))

        def enter(_event):
            self.canvas.itemconfig(track, outline=(UI["gold_bright"]))
            self.canvas.configure(cursor="hand2")

        def leave(_event):
            self.canvas.itemconfig(track, outline=(UI["gold"] if enabled else UI["gold_dark"]))
            self.canvas.configure(cursor="arrow")

        self.canvas.tag_bind(tag, "<Enter>", enter)
        self.canvas.tag_bind(tag, "<Leave>", leave)
        self.canvas.tag_bind(tag, "<Button-1>", lambda _event: command())
        return tag

    def show_main_menu(self) -> "None":
        self.mode = "menu"
        self.demo_mode = False
        self.overlay = None
        self.current_node = None
        self.clear_canvas()
        self.play_bgm()
        self.draw_background("shop_exterior", brightness=0.86)
        self.draw_scrim("light")
        self.canvas.create_rectangle(0, 0, 500, HEIGHT, fill=(UI["ink_deep"]), stipple="gray50", outline="")
        self.canvas.create_rectangle(0, 0, 500, HEIGHT, fill=(UI["ink"]), stipple="gray25", outline="")
        self.canvas.create_line(500, 0, 500, HEIGHT, fill=(UI["gold_dark"]), width=2)
        self.draw_art("chapter1_03_xiaoman_open_shop.png", 1000, 720, 610, 630)
        self.canvas.create_rectangle(68, 116, 75, 268, fill=(UI["vermilion"]), outline="")
        title_y, title_size = self._fit_title_stack("嵊笼乡", 178, base_y=98, top_margin=56)
        self.canvas.create_text(94, title_y, anchor="nw", text="嵊笼乡", fill=(UI["paper"]), font=(self.display_font(title_size, "bold")))
        self.canvas.create_text(96, 178, anchor="nw", text="剡城寻味", fill=(UI["gold_bright"]), font=(self.display_font(24, "bold")))
        self.draw_rule(96, 260, 426)
        self.draw_pleat_mark(96, 283)
        newest = self.save_manager.newest_slot()
        y = 286
        kx = "TsukuOldMin Kangxi"
        self.draw_button(96, y, 304, 46, "开始完整剧情", self.start_new_game, primary=True, font_family=kx)
        self.draw_button(96, y + 55, 304, 46, "第一章试玩 · 两道工序", self.start_chapter1_demo, font_family=kx)
        self.draw_button(96, y + 110, 304, 46, "第二章", self.start_chapter2_demo, font_family=kx)
        self.draw_button(96, y + 165, 304, 46, "继续", self.continue_game, disabled=(newest is None), font_family=kx)
        self.draw_button(96, y + 220, 304, 46, "读取存档", (lambda: self.show_save_overlay(True)), disabled=(newest is None), font_family=kx)
        self.draw_button(96, y + 280, 96, 42, "设置", self.show_settings, font_family=kx)
        self.draw_button(202, y + 280, 96, 42, "画廊", self.show_gallery, font_family=kx)
        self.draw_button(308, y + 280, 92, 42, "退出", self.on_close, font_family=kx)
        tagline = "一笼嵊州笼包，一张老面配方"
        tagline_x, tagline_size = self._fit_tagline_layout(tagline, kx)
        self.canvas.create_text(tagline_x,
          630,
          anchor="nw",
          text=tagline,
          fill=(UI["paper_dim"]),
          font=(self.font(tagline_size, family=kx)))

    def _fit_title_stack(self, title_text: "str", subtitle_y: "int", base_y: "int"=58, base_size: "int"=44, min_gap: "int"=24, top_margin: "int"=16, min_size: "int"=30) -> "tuple":
        """优先把标题上移改编字号，保证“嵊笼乡”与副标题不重叠。"""
        family = self.display_font_family
        size = base_size
        y = base_y
        measure_font = tkfont.Font(family=family, size=size, weight="bold")
        linespace = measure_font.metrics("linespace")
        gap = subtitle_y - (y + linespace)
        if gap < min_gap:
            y = max(top_margin, subtitle_y - min_gap - linespace)
            gap = subtitle_y - (y + linespace)
        while gap < min_gap and size > min_size:
            size -= 1
            measure_font.configure(size=size)
            linespace = measure_font.metrics("linespace")
            y = max(top_margin, subtitle_y - min_gap - linespace)
            gap = subtitle_y - (y + linespace)
        return (y, size)

    def _fit_tagline_layout(self, text: "str", font_family: "str", start_x: "int"=96, right_bound: "int"=484, min_x: "int"=24, base_size: "int"=12, min_size: "int"=8) -> "tuple":
        """先尝试把这句话往左挪出空间，实在放不下再缩字号，保证始终单行显示。"""
        measure_font = tkfont.Font(family=font_family, size=base_size)
        size = base_size
        width = measure_font.measure(text)
        x = start_x
        if x + width > right_bound:
            x = max(min_x, right_bound - width)
        while x + width > right_bound and size > min_size:
            size -= 1
            measure_font.configure(size=size)
            width = measure_font.measure(text)
            x = max(min_x, right_bound - width)
        return (x, size)

    def _clear_play_session(self) -> "None":
        """停止旧画面任务；新局与读档均不继承上一段交互的临时状态。"""
        self.cancel_jobs()
        if self.mini_game is not None:
            self.mini_game.done = True
            self.mini_game.stop()
        self.mini_game = None
        self.overlay = None
        dialog = getattr(self, 'pet_dialog', None)
        if dialog is not None:
            dialog.close()
        self.rollback_stack = []
        self.history = []
        self.confrontation_notice.clear()
        self.confrontation_evidence_pages.clear()
        self.typing = False
        self.full_text = ""
        self.text_item = None
        self.text_index = 0
        self.auto_mode = False
        self.skip_mode = False
        self.codex_page = 0
        self.gallery_page = 0
        self.gallery_zoom = None

    def start_new_game(self) -> "None":
        """清空上一局进度，从第一章开头进入剧情。"""
        self._clear_play_session()
        self.demo_mode = False
        self.state = copy.deepcopy(DEFAULT_STATE)
        brain = getattr(self, 'pet_brain', None)
        if brain is not None:
            brain._history.clear()
            brain._node_context = ""
        self.mode = "story"
        self.goto(DEFAULT_STATE['node'])
        self.autosave()

    def start_chapter1_demo(self) -> "None":
        """以干净状态体验厨房开场、和面与调馅；不写入完整剧情存档。"""
        self._clear_play_session()
        self.demo_mode = True
        self.state = copy.deepcopy(DEFAULT_STATE)
        brain = getattr(self, 'pet_brain', None)
        if brain is not None:
            brain._history.clear()
            brain._node_context = ""
        self.mode = "story"
        self.goto("k001")

    def render_chapter1_demo_complete(self) -> "None":
        """试玩终点卡：完成调馅后停在制皮之前。"""
        self.cancel_jobs()
        if self.mini_game is not None:
            self.mini_game.done = True
            self.mini_game.stop()
            self.mini_game = None
        self.mode = "demo_complete"
        self.overlay = None
        self.current_node_id = "s3_intro"
        self.state["node"] = "s3_intro"
        self.clear_canvas()
        self.draw_background("shop_interior", brightness=0.56)
        self.draw_scrim("heavy")
        self.draw_art("chapter1_01_steamer.png", 980, 505, 390, 390)
        self.draw_rule(110, 154, 720)
        self.canvas.create_text(112, 190, anchor="nw", text="第一笼包子 · 试玩小结",
            fill=UI["paper"], font=self.display_font(31, "bold"))
        self.canvas.create_text(114, 255, anchor="nw", text="你已经完成厨房开场、文化问答、和面与调馅。",
            fill=UI["paper_dim"], font=self.font(17), width=720)
        self.canvas.create_text(114, 302, anchor="nw", text="下一步是制皮：中间留骨，边上留路。",
            fill=UI["gold_bright"], font=self.font(17, "bold"), width=720)
        self.draw_rule(114, 360, 676)
        stats = "手艺  %s       城味  %s       蒸汽  %s" % (
            self.state.get("craft", 0), self.state.get("city_taste", 0), self.state.get("steam", 0))
        self.canvas.create_text(114, 395, anchor="nw", text=stats,
            fill=UI["bamboo_bright"], font=self.font(15, "bold"))
        self.canvas.create_text(114, 446, anchor="nw", text="试玩进度不会覆盖完整剧情存档。",
            fill=UI["paper_faint"], font=self.font(12))
        self.draw_button(114, 548, 250, 52, "从头再玩", self.start_chapter1_demo, primary=True)
        self.draw_button(386, 548, 250, 52, "返回主菜单", self.show_main_menu)

    def start_chapter2_demo(self) -> "None":
        """带着第一章结算状态直接进入第二章，方便试玩与调试。"""
        self.state = copy.deepcopy(DEFAULT_STATE)
        self.state.update({'node':"z2_001",
         'days_left':6,
         'city_taste':1,
         'recipes':[
          "第一褶·早起"],
         'flags':[
          "张思铭初识", "露馅哲学", "第一章收工"]})
        self.rollback_stack = []
        self.history = []
        self.confrontation_evidence_pages.clear()
        self.mode = "story"
        self.goto("z2_001")

    def start_chapter3_demo(self) -> "None":
        """带着前两章结算状态直接进入第三章，方便试玩与调试。"""
        self.state = copy.deepcopy(DEFAULT_STATE)
        self.state.update({
            'node': "z3_001",
            'days_left': 5,
            'city_taste': 2,
            'craft': 5,
            'recipes': ["第一褶·早起", "第二褶·掌心"],
            'flags': ["张思铭初识", "露馅哲学", "第一章收工", "第二章完成",
                       "心灵对质通关", "迟迟的童言三句", "蒸笼盖拓印完成"],
            'evidence': [
                "迟迟口供①·肉肉先碰到嘴唇",
                "迟迟口供②·味道先跑出来打招呼",
                "迟迟口供③·纸歪了像荡秋千",
                "食材卡片·猪肉", "食材卡片·豆腐", "食材卡片·青菜",
                "食材卡片·笋丁", "食材卡片·虾仁", "食材卡片·香菇", "食材卡片·梅干菜",
                "嵊州拼图·融合画面",
            ],
        })
        self.rollback_stack = []
        self.history = []
        self.confrontation_evidence_pages.clear()
        self.mode = "story"
        self.goto("z3_001")

    def start_chapter4_demo(self) -> "None":
        """带着前三章结算状态直接进入第四章，方便试玩与调试。"""
        self.state = copy.deepcopy(DEFAULT_STATE)
        self.state.update({
            'node': "z4_001",
            'days_left': 4,
            'city_taste': 4,
            'craft': 10,
            'recipes': ["第一褶·早起", "第二褶·掌心", "第三褶·四艺"],
            'flags': ["张思铭初识", "露馅哲学", "第一章收工", "第二章完成",
                       "心灵对质通关", "迟迟的童言三句", "蒸笼盖拓印完成",
                       "第三章完成", "非遗·竹编5/5", "非遗·面艺5/5", "非遗·越剧5/5",
                       "非遗·书法4/4", "非遗之心·四枚集齐"],
            'evidence': [
                "刻字竹板·「满」字拆解",
                "外公最后一页日记·一笼烟火即兰亭",
                "非遗之心碎片·竹编",
                "非遗之心碎片·面艺",
                "非遗之心碎片·越剧",
                "非遗之心碎片·书法",
                "迟迟口供①·肉肉先碰到嘴唇",
                "迟迟口供②·味道先跑出来打招呼",
                "迟迟口供③·纸歪了像荡秋千",
            ],
        })
        self.rollback_stack = []
        self.history = []
        self.confrontation_evidence_pages.clear()
        self.mode = "story"
        self.goto("z4_001")

    def start_chapter5_demo(self) -> "None":
        """带着前四章结算状态直接进入第五章，方便试玩与调试。"""
        self.state = copy.deepcopy(DEFAULT_STATE)
        self.state.update({
            'node': "z5_preface",
            'days_left': 3,
            'city_taste': 6,
            'craft': 15,
            'recipes': ["第一褶·早起", "第二褶·掌心", "第三褶·四艺", "第四褶·日子"],
            'flags': ["张思铭初识", "露馅哲学", "第一章收工", "第二章完成",
                       "心灵对质通关", "第三章完成", "第四章完成",
                       "匠人对质·第一轮·成功", "匠人对质·第二轮·成功",
                       "领悟·日子", "外公的老面配方"],
            'evidence': [
                "刻字竹片·外公与爷爷的约定",
                "外公手写尺寸单",
                "老面配方纸·日子",
                "竹编爷爷口供①·你是第一个来看我的",
                "竹编爷爷口供②·「做给你孙女」",
                "迟迟口供①·肉肉先碰到嘴唇",
            ],
        })
        self.rollback_stack = []
        self.history = []
        self.confrontation_evidence_pages.clear()
        self.mode = "story"
        self.goto("z5_preface")

    def start_chapter6_demo(self) -> "None":
        """带着前五章结算状态直接进入第六章，方便试玩与调试。"""
        self.state = copy.deepcopy(DEFAULT_STATE)
        self.state.update({
            'node': "z6_001",
            'days_left': 2,
            'city_taste': 9,
            'craft': 20,
            'bond_qiu': 4,
            'bond_zhao': 3,
            'recipes': ["第一褶·早起", "第二褶·掌心", "第三褶·四艺",
                         "第四褶·日子", "第五褶·共富园的温度"],
            'flags': ["张思铭初识", "露馅哲学", "第一章收工", "第二章完成",
                       "心灵对质通关", "第三章完成", "第四章完成", "第五章完成",
                       "羁绊·赵建国·面渣归面", "赵建国老面醒发成功",
                       "非遗之心·四枚集齐", "领悟·日子"],
            'evidence': [
                "张思铭·'这不是林叔的包子'",
                "迟迟·'味道先跑出来打招呼'",
                "竹编爷爷·'做给你孙女'",
                "赵建国·'你外公当年也这样'",
                "刘奶奶·'她想看时再交给她'",
                "老面配方纸·日子",
                "赵建国养的老面肥·活过来了",
            ],
        })
        self.rollback_stack = []
        self.history = []
        self.confrontation_evidence_pages.clear()
        self.mode = "story"
        self.goto("z6_001")

    def continue_game(self) -> "None":
        slot = self.save_manager.newest_slot()
        if slot:
            self.load_slot(slot)

    def snapshot(self) -> "None":
        self.rollback_stack.append(copy.deepcopy(self.state))
        if len(self.rollback_stack) > 60:
            self.rollback_stack.pop(0)

    def rollback(self) -> "None":
        if not self.rollback_stack:
            return
        restored = self.rollback_stack.pop()
        node_id = restored.get('node', DEFAULT_STATE['node'])
        if node_id not in STORY:
            node_id = DEFAULT_STATE['node']
        self.cancel_jobs()
        if self.mini_game is not None:
            self.mini_game.done = True
            self.mini_game.stop()
            self.mini_game = None
        self.state = restored
        self.confrontation_notice.clear()
        self.confrontation_evidence_pages.clear()
        self.goto(node_id, apply_effects=False, record=False)
        self.autosave()

    def normalize_state(self, loaded: "Dict[str, Any]") -> "Dict[str, Any]":
        SaveManager.validate_state(loaded)
        state = copy.deepcopy(DEFAULT_STATE)
        state.update(loaded)
        return state

    def save_slot(self, slot: "str") -> "None":
        if self.current_node_id:
            self.state["node"] = self.current_node_id
        self.save_manager.save(slot, self.state)
        if self.overlay == "save":
            self.show_save_overlay(False, notice=("已保存到 %s" % slot.replace("slot", "存档 ")))

    def load_slot(self, slot: "str") -> "None":
        try:
            payload = self.save_manager.load(slot)
            if payload is None:
                errors = getattr(self.save_manager, 'load_errors', {})
                raise ValueError(errors.get(slot, "该槽位没有可读取的存档"))
            SaveManager.validate_payload(payload)
            loaded_state = self.normalize_state(payload['state'])
        except (OSError, ValueError, TypeError, UnicodeError, RecursionError) as exc:
            self.show_save_overlay(True, notice=("读取失败，当前进度已保留：%s" % exc))
            return
        node_id = loaded_state.get("node", DEFAULT_STATE['node'])
        if node_id not in STORY:
            node_id = DEFAULT_STATE["node"]
            loaded_state["node"] = node_id
        self._clear_play_session()
        self.state = loaded_state
        self.mode = "story"
        self.goto(node_id, apply_effects=False, record=False)

    def slot_display_name(self, slot: "str") -> "str":
        if slot == "auto":
            return "自动存档"
        return "存档 %s" % slot.replace("slot", "")

    def confirm_delete_slot(self, slot: "str", load_mode: "bool") -> "None":
        label = self.slot_display_name(slot)
        if not self.save_manager.exists(slot):
            self.show_save_overlay(load_mode, notice=("%s 已不存在" % label))
            return
        detail = "\n\n自动存档会在继续游玩或退出时重新生成。" if slot == "auto" else ""
        confirmed = messagebox.askyesno("删除存档",
          ("确定删除%s吗？此操作无法撤销。%s" % (label, detail)),
          icon="warning",
          default=(messagebox.NO),
          parent=(self.root))
        if not confirmed:
            return
        try:
            deleted = self.save_manager.delete(slot)
            notice = "%s已删除" % label if deleted else "%s 已不存在" % label
        except OSError:
            notice = "删除失败：存档文件正在使用或没有访问权限"
        else:
            self.show_save_overlay(load_mode, notice=notice)

    def autosave(self) -> "None":
        if self.mode == "story":
            if self.current_node_id:
                self.state["node"] = self.current_node_id
                self.save_manager.save("auto", self.state)

    def apply_effects(self, effects: "Dict[str, Any]") -> "None":
        for (key, value) in effects.items():
            if key in ('reputation', 'craft', 'bond_qiu', 'bond_zhao', 'city_taste', 'steam', 'trust_chongren'):
                self.state[key] = int(self.state.get(key, 0)) + int(value)
            elif key == "recipe_add":
                recipes = self.state.setdefault("recipes", [])
                if value not in recipes:
                    recipes.append(value)
            elif key == "evidence_add":
                evidence = self.state.setdefault("evidence", [])
                if value not in evidence:
                    evidence.append(value)
            elif key == "evidence_add_list":
                # 一次性添加多个证据（避免Python字典重复key被覆盖）
                evidence = self.state.setdefault("evidence", [])
                for ev in value:
                    if ev not in evidence:
                        evidence.append(ev)
            elif key == "flag_add":
                flags = self.state.setdefault("flags", [])
                if value not in flags:
                    flags.append(value)
            else:
                self.state[key] = value
        steam = max(0, min(100, int(self.state.get("steam", 0))))
        if steam >= 100:
            self.state["steam_buff"] = int(self.state.get("steam_buff", 0)) + 1
            self.state["steam"] = 60
        else:
            self.state["steam"] = steam

    def goto(self, node_id, apply_effects=True, record=True):
        if node_id == "__menu__":
            self.show_main_menu()
            return
        node = STORY.get(node_id)
        if node is None:
            raise KeyError("Unknown story node: %s" % node_id)
        self.mode = "story"
        self.overlay = None
        self.current_node_id = node_id
        self.current_node = node
        self.state["node"] = node_id
        visited = self.state.setdefault("visited_nodes", [])
        if node_id not in visited:
            visited.append(node_id)
        applied = self.state.setdefault("applied_nodes", [])
        if apply_effects and node.get("effects"):
            if node_id not in applied:
                self.apply_effects(node["effects"])
                applied.append(node_id)
            if node.get("set_grade"):
                self.compute_grade(node)
            if node.get("autosave"):
                self.autosave()
        # 通知笼宝节点切换（M4 钩子：主动提示/章节过渡/上下文同步）
        pet = getattr(self, "pet", None)
        if pet is not None:
            try:
                pet.on_node_change(node_id, node)
            except Exception:
                pass
        kind = node["type"]
        if kind == "line":
            self.render_line(node, record=record)
        elif kind == "choice":
            self.render_choice(node)
        elif kind == "investigation":
            self.render_investigation(node)
        elif kind == "card":
            self.render_card(node)
        elif kind == "hotspot":
            self.render_hotspot(node)
        elif kind == "minigame":
            self.snapshot()
            mini_game_class = MINIGAME_TYPES.get(node.get("gameplay", "craft"), MiniGame)
            self.mini_game = mini_game_class(self, node)
            self.mini_game.start()
        elif kind == "confrontation":
            self.render_confrontation(node)
        elif kind == "ending":
            self.render_ending(node)
        elif kind == "grade_check":
            self.resolve_grade_check(node)
        else:
            raise ValueError("Unsupported story node type: %s" % kind)

    def render_scene_base(self, node: "Dict[str, Any]") -> "None":
        self.clear_canvas()
        self.draw_background((node.get("bg", "shop_interior")), brightness=(float(node.get("brightness", 1.0))))
        tint = node.get("tint")
        if tint:
            self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=tint, stipple=(node.get("tint_stipple", "gray25")), outline="")

    def _layout_hud_stats(self, texts: "List[str]", start_x: "int"=660, end_x: "int"=945, base_size: "int"=10, weight: "str"="bold", min_gap: "int"=14, min_size: "int"=6) -> "tuple":
        """\u4f9d\u6b21\u7d27\u8d34\u524d\u4e00\u9879\u6392\u5217\uff08\u76f8\u5f53\u4e8e\u4f18\u5148\u5de6\u79fb\uff09\uff0c\u5b9e\u5728\u653e\u4e0d\u4e0b\u518d\u7f29\u5c0f\u5b57\u53f7\u3002"""
        size = base_size
        while True:
            measure_font = tkfont.Font(family=(self.font_family), size=size, weight=weight)
            positions = []
            x = start_x
            for text in texts:
                positions.append(x)
                x += measure_font.measure(text) + min_gap
            if x - min_gap <= end_x or size <= min_size:
                return (positions, size)
            size -= 1

    def draw_hud(self) -> "None":
        if self.mode != "story" or not self.current_node_id:
            return
        self.canvas.create_rectangle(0, 0, WIDTH, 46, fill=(UI["ink_deep"]), stipple="gray25", outline="")
        self.canvas.create_rectangle(0, 0, 5, 46, fill=(UI["vermilion"]), outline="")
        self.canvas.create_line(0, 45, WIDTH, 45, fill=(UI["gold_dark"]), width=1)
        if self.current_node_id.startswith("z6_"):
            chapter_label = "第六章  无法割舍的一切"
        elif self.current_node_id.startswith("z5_"):
            chapter_label = "第五章  共富园的温度"
        elif self.current_node_id.startswith("z4_"):
            chapter_label = "第四章  手上有一把尺"
        elif self.current_node_id.startswith("z3_"):
            chapter_label = "第三章  墨韵传承"
        elif self.current_node_id.startswith("z2_"):
            chapter_label = "第二章  会打招呼的包子"
        else:
            chapter_label = "第一章·第一笼包子"
        self.canvas.create_text(20, 23, anchor="w", text=chapter_label, fill=(UI["paper"]), font=(self.display_font(14, "bold")))
        steam = int(self.state.get("steam", 0))
        steam_bar_left = 384
        steam_font = tkfont.Font(family=(self.font_family), size=11, weight="bold")
        steam_label_x = min(336, steam_bar_left - 10 - steam_font.measure("蒸汽"))
        self.canvas.create_text(steam_label_x, 23, anchor="w", text="蒸汽", fill=(UI["paper_dim"]), font=(self.font(11, "bold")))
        self.canvas.create_rectangle(384, 17, 512, 29, fill="#292d26", outline=(UI["gold_dark"]))
        steam_end = 385 + int(126 * steam / 100)
        self.canvas.create_rectangle(385, 18, steam_end, 28, fill=(UI["bamboo"]), outline="")
        self.canvas.create_line(steam_end, 15, steam_end, 31, fill=(UI["gold_bright"]), width=2)
        self.canvas.create_text(524, 23, anchor="w", text=(str(steam)), fill=(UI["gold_bright"]), font=(self.font(11, "bold")))
        if int(self.state.get("steam_buff", 0)) > 0:
            self.canvas.create_text(568, 23, anchor="w", text=("旺火 ×%d" % int(self.state.get("steam_buff", 0))), fill=(UI["vermilion_hover"]), font=(self.font(11, "bold")))
        bond_label = "信任" if self.current_node_id.startswith("z2_") else "羁绊"
        bond_value = self.state.get("trust_chongren", 0) if self.current_node_id.startswith("z2_") else self.state.get("bond_qiu", 0)
        stat_texts = [
         "口碑·%d" % self.state.get("reputation", 0),
         "手艺·%d" % self.state.get("craft", 0),
         "%s·%d" % (bond_label, bond_value),
         "配方·%d" % len(self.state.get("recipes", []))]
        stat_positions, stat_size = self._layout_hud_stats(stat_texts)
        for (stat_x, stat_text) in zip(stat_positions, stat_texts):
            self.canvas.create_text(stat_x, 23, anchor="w", text=stat_text, fill=(UI["paper"]), font=(self.font(stat_size, "bold")))
        quick = (
         (
          "笼宝", self._toggle_pet_dialog),
         (
          "主页", self.show_main_menu),
         (
          "存档", (lambda: self.show_save_overlay(False))),
         (
          "读档", (lambda: self.show_save_overlay(True))),
         (
          "图鉴", self.show_codex),
         (
          "画廊", self.show_gallery))
        x = 937
        for (label, command) in quick:
            self.draw_button(x, 8, 44, 29, label, command, font_size=9, text_padding=4, compact=True)
            x += 49

    def draw_portrait(self, portrait: "str", emotion: "str") -> "None":
        if not portrait:
            return
        side = "right" if portrait in PORTRAIT_SIDES else "left"
        (x1, x2) = (805, 1210) if side == "right" else (65, 470)
        (y1, y2) = (72, 535)
        w = x2 - x1
        h = y2 - y1
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2
        filename = self.portrait_filename(portrait, emotion)

        if filename:
            self.draw_art(filename, cx, y2 - 6, w - 20, h - 16)
        else:
            self.canvas.create_text(cx, cy - 10, text=("%s" % portrait), fill="#e8ddc4", font=(self.font(16, "bold")), width=(w - 60), justify="center")
            if emotion:
                self.canvas.create_text(cx, cy + 20, text=("〔%s〕" % emotion), fill="#c5a969", font=(self.font(12)))

    def render_line(self, node: "Dict[str, Any]", record: "bool"=True) -> "None":
        self.render_scene_base(node)
        self.draw_hud()
        self.draw_portrait(node.get("portrait", ""), node.get("emotion", ""))
        advance_tag = "advance_story"
        self.canvas.create_rectangle(35, 530, 1245, 712, fill=(UI["ink_deep"]), outline="", tags=(advance_tag,))
        self.canvas.create_rectangle(40, 522, 1240, 707, fill=(UI["ink_deep"]), stipple="gray50", outline="", tags=(advance_tag,))
        self.canvas.create_rectangle(40, 522, 1240, 707, fill=(UI["ink_panel"]), stipple="gray25", outline=(UI["gold_dark"]), width=2, tags=(advance_tag,))
        self.canvas.create_rectangle(46, 528, 1234, 701, outline="#403b2e", width=1, tags=(advance_tag,))
        self.canvas.create_rectangle(40, 522, 47, 707, fill=(UI["vermilion"]), outline="", tags=(advance_tag,))
        dialogue_font = "TsukuOldMin Kangxi"
        speaker = node.get("speaker", "")
        if speaker:
            self.canvas.create_rectangle(73, 501, 301, 546, fill=(UI["ink_deep"]), outline=(UI["gold"]), width=2, tags=(advance_tag,))
            self.canvas.create_rectangle(73, 501, 80, 546, fill=(UI["vermilion"]), outline="", tags=(advance_tag,))
            self.canvas.create_text(96, 523, anchor="w", text=speaker, fill=(UI["gold_bright"]), font=(self.display_font(18, "bold", dialogue_font)), tags=(advance_tag,))
        else:
            banner_family = dialogue_font or self.display_font_family
            banner_font = tkfont.Font(family=banner_family, size=13, weight="bold")
            banner_y = min(544, 568 - 6 - banner_font.metrics("linespace"))
            banner_y = max(531, banner_y)
            self.canvas.create_text(76, banner_y, anchor="nw", text="旁白", fill=(UI["gold"]), font=(self.display_font(13, "bold", dialogue_font)), tags=(advance_tag,))
        self.full_text = node.get("text", "")
        self.text_index = 0
        self.typing = True
        text_y = 564 if speaker else 568
        text_size = 15
        text_weight = "bold"
        self.text_item = self.canvas.create_text(78,
          text_y,
          anchor="nw",
          text="",
          fill=(UI["paper"]),
          font=(self.font(text_size, text_weight, family=dialogue_font)),
          width=1020,
          justify="left",
          tags=(
         advance_tag,))
        self.draw_pleat_mark(1139, 691, tags=(advance_tag,))
        self.canvas.create_text(1206, 674, text="﹀", fill=(UI["gold_bright"]), font=(self.display_font(18, "bold")), tags=(advance_tag,))
        self.canvas.tag_bind(advance_tag, "<Button-1>", lambda _event: self.advance_story())
        self.canvas.tag_bind(advance_tag, "<Enter>", lambda _event: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind(advance_tag, "<Leave>", lambda _event: self.canvas.configure(cursor="arrow"))
        self.draw_button(1068, 532, 70, 27, "自动", (self.toggle_auto), primary=(self.auto_mode), font_size=9, text_padding=6, compact=True)
        self.draw_button(1148, 532, 70, 27, "快进", (self.toggle_skip), primary=(self.skip_mode), font_size=9, text_padding=6, compact=True)
        if record:
            self.history.append({'speaker':speaker or "旁白",  'text':self.full_text})
            self.history = self.history[-120:]
        self.type_next_character()

    def type_next_character(self) -> "None":
        if not self.typing or self.text_item is None:
            return
        if self.text_index >= len(self.full_text):
            self.complete_typing()
            return
        step = 3 if self.skip_mode else 1
        self.text_index = min(len(self.full_text), self.text_index + step)
        self.canvas.itemconfig((self.text_item), text=(self.full_text[:self.text_index]))
        delay = 5 if self.skip_mode else int(self.state.get("text_speed", 24))
        self.type_job = self.root.after(delay, self.type_next_character)

    def complete_typing(self) -> "None":
        if self.text_item is not None:
            self.canvas.itemconfig((self.text_item), text=(self.full_text))
        self.typing = False
        self.type_job = None
        node = self.current_node or {}
        if self.auto_mode or self.skip_mode:
            if node.get("next"):
                delay = 130 if self.skip_mode else self.auto_delay
                self.auto_job = self.root.after(delay, self.advance_story)

    def advance_story(self) -> "None":
        if self.auto_job is not None:
            try:
                self.root.after_cancel(self.auto_job)
            except Exception:
                pass
            self.auto_job = None
        node = self.current_node or {}
        nxt = node.get("next")
        if nxt:
            self.goto(nxt)

    def render_card(self, node: "Dict[str, Any]") -> "None":
        self.render_scene_base(node)
        if node.get("title") == "嵊笼乡：剡城寻味":
            self.draw_art("chapter1_02_grandpa_xiaoman.png", 1010, 650, 460, 520)
        card_tag = "card_advance"
        self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=(UI["ink_deep"]), stipple="gray50", outline="", tags=(card_tag,))
        self.canvas.create_rectangle(82, 186, 90, 470, fill=(UI["vermilion"]), outline="", tags=(card_tag,))
        self.canvas.create_text(122, 211, anchor="nw", text=(node.get("kicker", "第一章")), fill=(UI["gold"]), font=(self.font(13, "bold")), tags=(card_tag,))
        self.canvas.create_text(118, 254, anchor="nw", text=(node.get("title", "")), fill=(UI["paper"]), font=(self.display_font(38, "bold")), width=1040, tags=(card_tag,))
        self.canvas.create_text(121, 420, anchor="nw", text=(node.get("subtitle", "")), fill=(UI["gold_bright"]), font=(self.display_font(18, "bold")), width=960, tags=(card_tag,))
        self.canvas.create_text(118, 648, anchor="nw", text="点击继续", fill=(UI["paper_faint"]), font=(self.font(12)), tags=(card_tag,))
        self.canvas.tag_bind(card_tag, "<Button-1>", lambda _event: self.advance_story())
        self.canvas.tag_bind(card_tag, "<Enter>", lambda _event: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind(card_tag, "<Leave>", lambda _event: self.canvas.configure(cursor="arrow"))

    def render_choice(self, node: "Dict[str, Any]") -> "None":
        self.render_scene_base(node)
        self.draw_hud()
        self.draw_portrait(node.get("portrait", ""), node.get("emotion", ""))
        self.draw_scrim("heavy")
        prompt = node.get("prompt", "做出选择")
        quiz_font = "TsukuOldMin Kangxi" if prompt.startswith("嵊州文化问答") else None
        context = node.get("context", "")
        self.canvas.create_text((WIDTH // 2), 138, text=prompt, fill=(UI["paper"]), font=(self.display_font(20, "bold", quiz_font)), width=1100, justify="center")
        if not quiz_font:
            self.canvas.create_text((WIDTH // 2), 216, text=context, fill=(UI["paper_dim"]), font=(self.font(14)), width=880, justify="center")
        options = node.get("options", [])
        button_h = 86
        gap = 16
        total = len(options) * button_h + max(0, len(options) - 1) * gap
        y = 276 + max(0, (290 - total) // 2)
        for option in options:
            self.draw_choice_button((WIDTH // 2 - 360),
              y,
              720,
              button_h,
              (option["label"]),
              (option.get("note", "")),
              (lambda opt=option: self.choose(opt)),
              primary=False if quiz_font else (bool(option.get("primary", False))),
              font_family=quiz_font)
            y += button_h + gap
        if quiz_font and context:
            context_y = min(y + 22, HEIGHT - 40)
            self.canvas.create_text((WIDTH // 2), context_y, text=context, fill=(UI["paper_dim"]), font=(self.font(14, family=quiz_font)), width=880, justify="center")


    def choose(self, option: "Dict[str, Any]") -> "None":
        self.snapshot()
        if option.get("effects"):
            self.apply_effects(option["effects"])
        self.state.setdefault("choices", {})[self.current_node_id] = option.get("id", option["label"])
        self.autosave()
        # 通知笼宝玩家做了选择（M4 钩子：取消 stuck 计时 / primary 正反馈）
        pet = getattr(self, "pet", None)
        if pet is not None:
            try:
                pet.on_choice_made(option)
            except Exception:
                pass
        self.goto(option["next"])

    def evidence_catalog(self) -> "Dict[str, Dict[str, str]]":
        catalog = {}
        for story_node in STORY.values():
            evidence_field = story_node.get("evidence", [])
            if isinstance(evidence_field, str):
                evidence_field = [evidence_field]
            if not isinstance(evidence_field, list):
                continue
            for item in evidence_field:
                if isinstance(item, dict):
                    evidence_id = item.get("id", item.get("label", ""))
                    if evidence_id and evidence_id not in catalog:
                        catalog[evidence_id] = {'id':evidence_id,
                         'label':item.get("label", evidence_id),
                         'detail':item.get("detail", "调查中取得的证物。")}
                elif isinstance(item, str) and item:
                    if item not in catalog:
                        catalog[item] = {'id':item, 'label':item, 'detail':"调查中取得的证物。"}

        for evidence_id in self.state.get("evidence", []):
            catalog.setdefault(evidence_id, {'id':evidence_id, 
             'label':evidence_id,  'detail':"调查中取得的证物。"})

        return catalog

    def render_investigation(self, node: "Dict[str, Any]") -> "None":
        self.render_scene_base(node)
        self.draw_hud()
        self.draw_scrim("heavy")
        flags = set(self.state.get("flags", []))
        owned = set(self.state.get("evidence", []))
        locations = node.get("locations", [])

        def location_complete(item):
            return bool(item.get("complete_flag") and item["complete_flag"] in flags or item.get("complete_evidence") and item["complete_evidence"] in owned)

        completed = sum((1 for item in locations if location_complete(item)))
        goals = node.get("evidence_goal", [])
        catalog = self.evidence_catalog()
        self.canvas.create_rectangle(0, 46, WIDTH, 104, fill=(UI["ink_deep"]), stipple="gray50", outline="")
        self.canvas.create_line(0, 103, WIDTH, 103, fill=(UI["gold_dark"]), width=1)
        self.canvas.create_text(70, 74, anchor="w", text=(node.get("title", "古镇调查")), fill=(UI["paper"]), font=(self.display_font(22, "bold")))
        self.canvas.create_text(1210,
          74,
          anchor="e",
          text=("地点 %d/%d  ·  关键证物 %d/%d" % (completed, len(locations), sum((1 for item in goals if item in owned)), len(goals))),
          fill=(UI["gold_bright"]),
          font=(self.font(11, "bold")))
        self.canvas.create_text(70, 140, anchor="nw", text=(node.get("context", "选择下一处调查地点。")), fill=(UI["paper_dim"]), font=(self.font(12)), width=720)
        x_positions = (70, 445)
        y_positions = (168, 300, 432)
        for (index, location) in enumerate(locations[:6]):
            x = x_positions[index % 2]
            y = y_positions[index // 2]
            complete = location_complete(location)
            locked = any((required not in flags for required in location.get("requires_flags", []))) or any((required not in owned for required in location.get("requires_evidence", [])))
            if not complete or locked:
                self.draw_panel(x, y, x + 345, y + 108)
                accent = UI["bamboo"] if complete else UI["disabled"]
                self.canvas.create_rectangle(x, y, (x + 7), (y + 108), fill=accent, outline="")
                status = "已调查" if complete else "尚未开放"
                self.canvas.create_text((x + 28), (y + 27), anchor="w", text=("%s · %s" % (status, location["label"])), fill=(UI["paper_dim"] if complete else UI["paper_faint"]), font=(self.font(15, "bold")), width=290)
                self.canvas.create_text((x + 28), (y + 68), anchor="w", text=(location.get("note", "")), fill=(UI["paper_faint"]), font=(self.font(11)), width=290)
            else:
                self.draw_choice_button(x, y, 345, 108, "调查 · " + location["label"], location.get("note", ""), lambda item=location: self.choose_investigation_location(item))

        self.draw_panel(825, 126, 1210, 612)
        self.canvas.create_text(860, 162, anchor="nw", text="案情卷宗", fill=(UI["paper"]), font=(self.display_font(23, "bold")))
        self.canvas.create_text(860, 202, anchor="nw", text="当前已入册", fill=(UI["paper_faint"]), font=(self.font(11, "bold")))
        y = 234
        for evidence_id in goals[:6]:
            found = evidence_id in owned
            item = catalog.get(evidence_id, {"label": evidence_id})
            self.canvas.create_rectangle(860, (y + 3), 874, (y + 17), fill=(UI["bamboo_bright"] if found else UI["disabled"]), outline=(UI["gold_dark"]))
            self.canvas.create_text(888, (y + 10), anchor="w", text=(item.get("label", evidence_id) if found else "？？？"), fill=(UI["paper_dim"] if found else UI["paper_faint"]), font=(self.font(12, "bold" if found else "normal")), width=270)
            y += 40

        resume = self.state.setdefault("investigation_resume", {}).get(self.current_node_id)
        target = resume or node.get("confrontation_next")
        action_locked = any((required not in flags for required in node.get("action_requires_flags", []))) or any((required not in owned for required in node.get("action_requires_evidence", [])))
        target_title = STORY.get(target, {}).get("title", "第一轮证词") if target else ""
        self.canvas.create_text(860, 494, anchor="nw", text="质证进度", fill=(UI["paper_faint"]), font=(self.font(11, "bold")))
        self.canvas.create_text(860, 520, anchor="nw", text=("还需完成现场调查" if action_locked else target_title), fill=(UI["gold_bright"]), font=(self.font(12, "bold")), width=300)
        self.draw_button(850,
          554,
          335,
          42,
          (node.get("action_label", "带现有证据去质证")),
          (lambda: self.start_investigation_confrontation(node)),
          primary=True,
          disabled=(not bool(target) or action_locked),
          font_size=13)

    def choose_investigation_location(self, location: "Dict[str, Any]") -> "None":
        self.snapshot()
        self.state.setdefault("choices", {})[self.current_node_id] = location.get("id", location["label"])
        self.autosave()
        self.goto(location["next"])

    def start_investigation_confrontation(self, node: "Dict[str, Any]") -> "None":
        hub_id = self.current_node_id
        target = self.state.setdefault("investigation_resume", {}).get(hub_id) or node.get("confrontation_next")
        if not target:
            return
        self.snapshot()
        self.state.setdefault("choices", {})[hub_id] = "confrontation"
        self.autosave()
        self.goto(target)

    def return_to_investigation(self, node: "Dict[str, Any]") -> "None":
        hub_id = node.get("investigation_next")
        if not hub_id:
            return
        self.snapshot()
        self.state.setdefault("investigation_resume", {})[hub_id] = self.current_node_id
        self.autosave()
        self.goto(hub_id)

    def change_evidence_page(self, delta: "int") -> "None":
        if not self.current_node or self.current_node.get("type") != "confrontation":
            return
        page = int(self.confrontation_evidence_pages.get(self.current_node_id, 0)) + delta
        self.confrontation_evidence_pages[self.current_node_id] = max(0, page)
        self.render_confrontation(self.current_node)

    def render_confrontation(self, node: "Dict[str, Any]") -> "None":
        self.render_scene_base(node)
        self.draw_hud()
        self.draw_portrait(node.get("portrait", ""), node.get("emotion", ""))
        self.draw_scrim("medium")
        self.canvas.create_rectangle(0, 46, WIDTH, 90, fill=(UI["ink_deep"]), stipple="gray50", outline="")
        self.canvas.create_line(0, 89, WIDTH, 89, fill=(UI["gold_dark"]), width=1)
        self.canvas.create_text(78, 68, anchor="w", text=(node.get("title", "街坊对质")), fill=(UI["gold_bright"]), font=(self.display_font(17, "bold")))
        self.canvas.create_text(1180, 68, anchor="e", text="证词  ·  矛盾  ·  举证", fill=(UI["paper_dim"]), font=(self.font(12, "bold")))
        self.draw_panel(70, 126, 742, 612)
        self.canvas.create_text(104, 164, anchor="nw", text=(node.get("speaker", "证人")), fill=(UI["gold"]), font=(self.font(13, "bold")))
        self.canvas.create_text(104, 206, anchor="nw", text=(node.get("statement", "")), fill=(UI["paper"]), font=(self.display_font(25, "bold")), width=582)
        self.canvas.create_text(104, 376, anchor="nw", text=(node.get("prompt", "")), fill=(UI["paper_dim"]), font=(self.font(16)), width=584)
        misses = int(self.state.setdefault("confrontation_misses", {}).get(self.current_node_id, 0))
        self.canvas.create_text(104, 464, anchor="nw", text="情绪余量", fill=(UI["paper_faint"]), font=(self.font(12, "bold")))
        for index in range(3):
            color = UI["vermilion"] if index < misses else UI["bamboo_bright"]
            self.canvas.create_rectangle((220 + index * 34), 461, (244 + index * 34), 485, fill=color, outline=(UI["gold_dark"]))

        notice = self.confrontation_notice.get(self.current_node_id, "")
        # 确保本节点定义的证据已入册（防止从demo跳转或漏收集时证据册为空而卡死）
        node_evidence = node.get("evidence", [])
        if isinstance(node_evidence, list):
            for item in node_evidence:
                eid = item.get("id", item) if isinstance(item, dict) else item
                if eid and eid not in self.state.get("evidence", []):
                    self.state.setdefault("evidence", []).append(eid)
        owned_ids = list(self.state.get("evidence", []))
        if node.get("correct_evidence") not in set(owned_ids):
            notice = "现有证据还不能击破这句证词。先返回调查其他地点。"
        if notice:
            self.canvas.create_text(104, 510, anchor="nw", text=notice, fill="#d9a099", font=(self.font(13, "bold")), width=560)
        if node.get("investigation_next"):
            self.draw_button(104,
              560,
              220,
              42,
              "返回调查",
              (lambda: self.return_to_investigation(node)),
              font_size=13)
        self.draw_panel(778, 126, 1210, 612)
        self.canvas.create_text(814, 164, anchor="nw", text="证据册", fill=(UI["paper"]), font=(self.display_font(24, "bold")))
        self.canvas.create_text(814, 206, anchor="nw", text="只显示已经找到的证物。", fill=(UI["paper_faint"]), font=(self.font(12)), width=330)
        catalog = self.evidence_catalog()
        page_size = 3
        total_pages = max(1, int(math.ceil(len(owned_ids) / float(page_size))))
        page = min(int(self.confrontation_evidence_pages.get(self.current_node_id, 0)), total_pages - 1)
        self.confrontation_evidence_pages[self.current_node_id] = page
        page_ids = owned_ids[page * page_size:(page + 1) * page_size]
        if not page_ids:
            self.canvas.create_text(994, 355, text="证据册还是空的\n先返回现场调查", fill=(UI["paper_faint"]), font=(self.font(15, "bold")), justify="center")
        y = 232
        card_x = 854
        card_w = 340
        card_h = 104
        for evidence_id in page_ids:
            evidence = catalog[evidence_id]
            tag = "evcard_%s" % evidence_id
            self.canvas.create_rectangle(card_x, y, card_x + card_w, y + card_h,
                fill=(UI["ink"]), outline=(UI["gold_dark"]), width=2, tags=(tag,))
            self.canvas.create_rectangle(card_x, y, card_x + 6, y + card_h,
                fill=(UI["bamboo_bright"]), outline="", tags=(tag,))
            label = evidence.get("label", evidence_id)
            if len(label) > 12:
                label = label[:12] + "…"
            detail = evidence.get("detail", "")
            if len(detail) > 18:
                detail = detail[:18] + "…"
            self.canvas.create_text(card_x + 22, y + 12, anchor="nw",
                text=label,
                fill=(UI["paper"]), font=(self.font(13, "bold")),
                width=(card_w - 44), tags=(tag,))
            self.canvas.create_text(card_x + 22, y + 56, anchor="nw",
                text=detail,
                fill=(UI["paper_faint"]), font=(self.font(10)),
                width=(card_w - 44), tags=(tag,))
            self.canvas.tag_bind(tag, "<Enter>", lambda _e: self.canvas.configure(cursor="hand2"))
            self.canvas.tag_bind(tag, "<Leave>", lambda _e: self.canvas.configure(cursor="arrow"))
            self.canvas.tag_bind(tag, "<Button-1>", lambda _e, eid=evidence_id: self.present_evidence(node, eid))
            y += 114

        if total_pages > 1:
            self.draw_button(814, 578, 84, 32, "上一页", (lambda: self.change_evidence_page(-1)), disabled=(page == 0), compact=True, font_size=11)
            self.canvas.create_text(994, 594, text=("%d / %d" % (page + 1, total_pages)), fill=(UI["paper_faint"]), font=(self.font(11, "bold")))
            self.draw_button(1112, 578, 84, 32, "下一页", (lambda: self.change_evidence_page(1)), disabled=(page >= total_pages - 1), compact=True, font_size=11)

    def present_evidence(self, node: "Dict[str, Any]", evidence_id: "str") -> "None":
        if self.mode != "story" or not self.current_node_id:
            return
        if evidence_id not in set(self.state.get("evidence", [])):
            self.confrontation_notice[self.current_node_id] = "这件证物还没有入册。先返回调查现场。"
            self.render_confrontation(node)
            return
        self.snapshot()
        self.state.setdefault("choices", {})[self.current_node_id] = evidence_id
        misses_by_node = self.state.setdefault("confrontation_misses", {})
        acceptable = node.get("acceptable_evidence", [])
        if isinstance(acceptable, str):
            acceptable = [acceptable]
        accepted_ids = set(acceptable)
        accepted_ids.add(node.get("correct_evidence"))
        if evidence_id in accepted_ids:
            marker = self.current_node_id + ":success"
            applied = self.state.setdefault("applied_nodes", [])
            if marker not in applied:
                if node.get("success_effects"):
                    self.apply_effects(node["success_effects"])
                applied.append(marker)
            misses_by_node[self.current_node_id] = 0
            self.confrontation_notice.pop(self.current_node_id, None)
            self.goto(node["success_next"])
            self.autosave()  # 存的是成功后的节点；旧版存档带成功标记仍可继续
            return
        else:
            misses = int(misses_by_node.get(self.current_node_id, 0)) + 1
            misses_by_node[self.current_node_id] = misses
            if misses >= 3:
                if node.get("fail_next"):
                    misses_by_node[self.current_node_id] = 0
                    self.confrontation_notice.pop(self.current_node_id, None)
                    self.goto(node["fail_next"])
                    self.autosave()
                    return
            self.confrontation_notice[self.current_node_id] = "这件证物压不住这句证词，再看它真正绕开的地方。"
            self.autosave()
            self.render_confrontation(node)

    def render_hotspot(self, node: "Dict[str, Any]") -> "None":
        self.render_scene_base(node)
        self.draw_hud()
        self.canvas.create_rectangle(0, 46, WIDTH, 76, fill=(UI["ink_deep"]), stipple="gray50", outline="")
        self.canvas.create_line(0, 75, WIDTH, 75, fill=(UI["gold_dark"]), width=1)
        self.canvas.create_text((WIDTH // 2), 61, text=(node.get("prompt", "查看画面中的线索")), fill=(UI["paper"]), font=(self.font(13, "bold")))
        (x, y) = node.get("position", (640, 390))
        tag = "story_hotspot"
        self.canvas.create_oval((x - 52), (y - 52), (x + 52), (y + 52), outline=(UI["gold_bright"]), width=3, dash=(7,
                                                                                                                    6), tags=(tag,))
        self.canvas.create_oval((x - 31), (y - 31), (x + 31), (y + 31), fill=(UI["vermilion"]), stipple="gray50", outline=(UI["gold"]), width=2, tags=(tag,))
        self.canvas.create_text(x, y, text="查看", fill=(UI["paper"]), font=(self.display_font(14, "bold")), tags=(tag,))
        self.canvas.tag_bind(tag, "<Enter>", lambda _event: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind(tag, "<Leave>", lambda _event: self.canvas.configure(cursor="arrow"))
        self.canvas.tag_bind(tag, "<Button-1>", lambda _event: self.open_hotspot(node))

    def open_hotspot(self, node: "Dict[str, Any]") -> "None":
        self.snapshot()
        if node.get("effects"):
            self.apply_effects(node["effects"])
        self.goto(node["next"])

    def apply_minigame_result(self, node, quality, average, scores, replay=False):
        key = node.get("order_key", self.current_node_id)
        results = self.state.setdefault("minigame_results", {})
        results[key] = {'quality':quality,  'average':round(average, 2),  'stages':[round(x, 2) for x in scores]}
        completed = self.state.setdefault("completed_minigames", [])
        route = node.get("quality_routes", {}).get(quality, {})
        reward_table = node.get("rewards", {})
        effects = route.get("effects", reward_table.get(quality, {}))
        if key not in completed:
            combined = dict(effects)
            steam_bonus = {'惊艳':6,  '合格':3,  '普通':1}.get(quality, 1)
            combined["steam"] = int(combined.get("steam", 0)) + steam_bonus
            self.apply_effects(combined)
            completed.append(key)
        elif replay:
            practice = {k: v for k, v in effects.items() if k in ('craft', 'steam')}
            self.apply_effects(practice)
        self.autosave()

    def replay_minigame(self) -> "None":
        """结果页的“再试一次”：重开一局练习，只结算手艺与蒸汽。"""
        if not self.mini_game:
            return
        node = self.mini_game.node
        mini_game_class = MINIGAME_TYPES.get(node.get("gameplay", "craft"), MiniGame)
        self.mini_game = mini_game_class(self, node)
        self.mini_game.replay = True
        self.mini_game.start()

    def resolve_grade_check(self, node: "Dict[str, Any]") -> "None":
        grade = self.compute_grade(node)
        effects = node.get("grade_effects", {}).get(grade, {})
        marker = self.current_node_id + ":" + grade
        applied = self.state.setdefault("applied_nodes", [])
        if marker not in applied:
            self.apply_effects(effects)
            applied.append(marker)
        self.goto(node["grade_routes"][grade])

    def eval_condition(self, condition: "str") -> "bool":
        """求值脚本里的评级条件。内容文件的 when 是唯一事实源，引擎不再硬编码。

        只允许对 state 中的名字做简单比较（内容为开发者自持，非玩家输入）。
        """
        if not condition:
            return True
        namespace = {}
        for (key, value) in self.state.items():
            if isinstance(value, bool):
                namespace[key] = value
            elif isinstance(value, (int, float)):
                namespace[key] = value
            else:
                if isinstance(value, str):
                    try:
                        namespace[key] = float(value) if "." in value else int(value)
                    except ValueError:
                        namespace[key] = value

                namespace[key] = value

        try:
            return bool(eval(condition, {"__builtins__": {}}, namespace))
        except Exception:
            return False

    def compute_grade(self, node: "Dict[str, Any]") -> "str":
        grade_when = node.get("grade_when")
        if not grade_when:
            existing = self.state.get("chapter1_grade", "unset")
            if existing in ('high', 'mid', 'low'):
                return existing
            return "low"
        for grade in ('high', 'mid', 'low'):
            if self.eval_condition(grade_when.get(grade, "")):
                self.state["chapter1_grade"] = grade
                return grade
        self.state["chapter1_grade"] = "low"
        return "low"

    def _layout_ending_header(self, title_text: "str", title_size: "int", grade_text: "str", grade_size: "int", quote_top: "int", family: "str", gap: "int"=15, top_margin: "int"=20, title_y: "int"=68, grade_y: "int"=108) -> "tuple":
        """评级文字与引言重叠时优先上移评级文字；若因此压到标题，再一并上移标题，但保留顶部安全距离。

        用 tkfont 直接测量未缩放的逻辑像素高度（而不是在 ScaledCanvas 上探测），
        避免全屏/窗口缩放时字体已经被 scale_factor 放大一次，
        与这里仍是逻辑坐标的 quote_top/gap 相减后被二次缩放，导致文字飞出屏幕。
        """

        def probe_height(text, size, weight):
            probe_font = tkfont.Font(family=family, size=size, weight=weight)
            return probe_font.metrics("linespace")

        grade_height = probe_height(grade_text, grade_size, "bold")
        new_grade_y = quote_top - gap - grade_height
        title_height = probe_height(title_text, title_size, "bold")
        new_title_y = title_y
        if new_grade_y - gap < new_title_y + title_height:
            new_title_y = new_grade_y - gap - title_height
        new_title_y = max(top_margin, new_title_y)
        return (
         new_title_y, new_grade_y)

    def render_ending(self, node: "Dict[str, Any]") -> "None":
        grade = self.state.get("chapter1_grade", "low") or "low"
        if grade not in ('high', 'mid', 'low'):
            grade = "low"
        if "第一褶·早起" not in self.state.setdefault("recipes", []):
            self.state["recipes"].append("第一褶·早起")
        self.state["city_taste"] = max(1, int(self.state.get("city_taste", 0)))
        flags = self.state.setdefault("flags", [])
        for flag in ('张思铭初识', '露馅哲学'):
            if flag not in flags:
                flags.append(flag)

        if "第一章收工" not in flags:
            self.state["days_left"] = max(1, int(self.state.get("days_left", 7)) - 1)
            flags.append("第一章收工")
        self.autosave()
        self.clear_canvas()
        self.draw_background((node.get("bg", "shop_exterior")), brightness=0.7)
        self.draw_scrim("medium")
        self.draw_art("chapter1_01_steamer.png", 1050, 620, 395, 490)
        kx = "TsukuOldMin Kangxi"
        grade_name = {'high':"烟火入心",  'mid':"守灶有声",  'low':"第一笼起步"}[grade]
        grade_color = {'high':UI["gold_bright"],  'mid':UI["bamboo_bright"],  'low':UI["paper_faint"]}[grade]
        (title_y, grade_y) = self._layout_ending_header("第一章完成", 14, grade_name, 40, 200, kx)
        self.canvas.create_rectangle(70, 66, 77, 218, fill=(UI["vermilion"]), outline="")
        self.canvas.create_text(96, title_y, anchor="nw", text="第一章完成", fill=(UI["paper_dim"]), font=(self.font(14, "bold", kx)))
        self.canvas.create_text(92, grade_y, anchor="nw", text=grade_name, fill=grade_color, font=(self.display_font(40, "bold", kx)))
        self.canvas.create_text(96, 200, anchor="nw", text=(node.get("quote", "记住不同的人为什么赶早。")), fill=(UI["paper"]), font=(self.font(17, family=kx)), width=700)
        self.draw_pleat_mark(94, 255)
        stats = (
         (
          "口碑", str(self.state.get("reputation", 0))),
         (
          "手艺", str(self.state.get("craft", 0))),
         (
          "张思铭羁绊", str(self.state.get("bond_qiu", 0))),
         (
          "蒸汽值", str(self.state.get("steam", 0))))
        for (index, (label, value)) in enumerate(stats):
            x = 80 + index % 2 * 240
            y = 300 + index // 2 * 110
            self.canvas.create_text(x, y, anchor="nw", text=label, fill=(UI["paper_faint"]), font=(self.font(12, "bold", kx)))
            self.canvas.create_text(x, (y + 25), anchor="nw", text=value, fill=(UI["paper"]), font=(self.display_font(28, "bold", kx)))

        self.draw_button(78, 594, 270, 54, "明早开门营业", (lambda: self.goto(node["go_next"])), primary=True, font_family=kx)
        self.draw_button(366, 594, 220, 54, "暂时收工", self.show_main_menu, font_family=kx)
        self.draw_button(604, 594, 210, 54, "保存进度", (lambda: self.show_save_overlay(False)), font_family=kx)

    def on_advance_key(self, _event: "Any"=None) -> "None":
        if self.overlay:
            return
        if self.mode == "minigame":
            if self.mini_game:
                if self.mini_game.result_ready:
                    self.mini_game.continue_story()
                else:
                    self.mini_game.action()
                return
        self.advance_story()

    def _on_window_resize(self, event: "Any"=None) -> "None":
        """窗口大小变化后，异步刷新视口和字体缩放缓存。只响应顶层 root 事件，避免子控件 Configure 风暴。"""
        if event is not None and event.widget is not self.root:
            return
        if not self.is_fullscreen:
            try:
                zoomed = self.root.state() == "zoomed"
            except Exception:
                zoomed = False
            if zoomed:
                self._enter_fullscreen_on_start()
                return
        if self._resize_job is not None:
            try:
                self.root.after_cancel(self._resize_job)
            except Exception:
                pass
        self._resize_job = self.root.after(150, self._do_resize_refresh)

    def _do_resize_refresh(self) -> "None":
        self._resize_job = None
        self.root.update_idletasks()
        self.canvas.refresh_viewport()
        # 同步 GameApp.scale 到画布缩放系数，保证 pick_font 字号与画面一致
        self.scale = self.canvas.scale_factor
        # 清掉字体缓存，避免不同缩放下复用了旧字号
        self.font_cache.clear()
        self.redraw_current_view()

    def toggle_fullscreen(self, _event: "Any"=None) -> "None":
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)
        if not self.is_fullscreen:
            try:
                if self.root.state() == "zoomed":
                    self.root.state("normal")
            except Exception:
                pass
            self.root.geometry("%dx%d" % (WIDTH, HEIGHT))
        self.root.update_idletasks()
        self.canvas.refresh_viewport()
        self.scale = self.canvas.scale_factor
        self.font_cache.clear()
        self.root.after(60, self.redraw_current_view)

    def play_bgm(self) -> "None":
        """循环播放主题BGM（Windows winsound，异步循环）。"""
        if not self.bgm_enabled or self._bgm_playing:
            return
        if not os.path.isfile(self.bgm_path):
            return
        try:
            winsound.PlaySound(self.bgm_path, winsound.SND_LOOP | winsound.SND_ASYNC)
            self._bgm_playing = True
        except Exception:
            pass

    def stop_bgm(self) -> "None":
        """停止BGM播放。"""
        if self._bgm_playing:
            try:
                winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception:
                pass
            self._bgm_playing = False

    def toggle_bgm(self) -> "None":
        """切换BGM开关。"""
        self.bgm_enabled = not self.bgm_enabled
        if self.bgm_enabled:
            self.play_bgm()
        else:
            self.stop_bgm()
        if self.overlay == "settings":
            self.show_settings()

    def redraw_current_view(self) -> "None":
        self.root.update_idletasks()
        self.canvas.refresh_viewport()
        if self.overlay == "settings":
            self.show_settings()
        elif self.overlay == "pet_settings":
            self.show_pet_settings()
        elif self.overlay == "pause":
            self.show_pause_menu()
        elif self.overlay == "save":
            self.show_save_overlay(False)
        elif self.overlay == "load":
            self.show_save_overlay(True)
        elif self.overlay == "codex":
            self.draw_codex()
        elif self.mode == "menu":
            self.show_main_menu()
        elif self.mode == "minigame" and self.mini_game:
            if self.mini_game.result_ready:
                self.mini_game.render_result(self.mini_game.result_quality, self.mini_game.result_average)
            else:
                self.mini_game.render_stage()
        elif self.current_node_id:
            self.goto((self.current_node_id), apply_effects=False, record=False)

    def on_escape(self, _event: "Any"=None) -> "None":
        if self.mode == "menu":
            if self.overlay:
                self.show_main_menu()
            return
        if self.mode == "minigame":
            return
        # 笼宝对话框：用 dialog.close() 走自己的清理流程
        dialog = getattr(self, "pet_dialog", None)
        if dialog is not None and dialog.is_open:
            dialog.close()
            return
        if self.overlay:
            self.overlay = None
            if self.current_node_id:
                self.goto((self.current_node_id), apply_effects=False, record=False)
        else:
            self.show_pause_menu()

    def show_pause_menu(self) -> "None":
        if self.mode != "story":
            return
        self.overlay = "pause"
        self.draw_overlay_base("暂停", (self.current_node or {}).get("bg", "shop_interior"), "暂歇片刻")
        labels = (
         (
          "继续游戏", self.close_overlay, True),
         (
          "保存进度", (lambda: self.show_save_overlay(False)), False),
         (
          "读取存档", (lambda: self.show_save_overlay(True)), False),
         (
          "笼宝设置", self.show_pet_settings, False),
         (
          "设置", self.show_settings, False),
         (
          "返回标题", self.show_main_menu, False))
        y = 178
        for (label, command, primary) in labels:
            self.draw_button(90, y, 330, 50, label, command, primary=primary)
            y += 56

    def close_overlay(self) -> "None":
        self.overlay = None
        if self.current_node_id:
            self.goto((self.current_node_id), apply_effects=False, record=False)
        else:
            self.show_main_menu()

    def _toggle_pet_dialog(self) -> None:
        """切换笼宝对话框：已开则关闭，未开则打开。"""
        dialog = getattr(self, "pet_dialog", None)
        if dialog is None:
            return
        if dialog.is_open:
            dialog.close()
        else:
            if self.mode != "story":
                return
            # 已有 overlay（设置/暂停等）则不抢占
            if self.overlay is not None and self.overlay != "pet_dialog":
                return
            dialog.open()

    def show_pet_settings(self) -> None:
        """笼宝设置面板：API Key、语音开关、PTT 开关、TTS 音色、用量。"""
        if self.pet_config is None:
            # 兜底：直接走通用设置
            self.show_settings()
            return
        self.overlay = "pet_settings"
        self.draw_overlay_base("笼宝设置", "shop_interior", "语音 / 文字 / API Key")
        self.draw_panel(160, 190, 1120, 560)
        cfg = self.pet_config

        # 1) GLM API Key
        y = 224
        self.canvas.create_text(180, y + 12, anchor="w", text="GLM API Key",
                                fill=UI["paper_dim"], font=self.font(14, "bold"))
        mask = cfg.mask_key() or "未配置（将使用本地知识库兜底）"
        self.canvas.create_text(720, y + 12, anchor="w", text=mask,
                                fill=UI["gold_bright"] if cfg.has_key else UI["paper_faint"],
                                font=self.font(12))
        self.draw_button(900, y - 4, 140, 32, "修改 Key", self._edit_pet_api_key, compact=True)
        self.canvas.create_line(178, y + 48, 1100, y + 48, fill="#3f3b30", width=1)

        # 2) 语音朗读（TTS）
        y = 292
        self.canvas.create_text(180, y + 12, anchor="w", text="笼宝语音朗读",
                                fill=UI["paper_dim"], font=self.font(14, "bold"))
        self.draw_toggle(720, y - 6, cfg.voice_enabled, self._toggle_pet_voice)
        self.canvas.create_text(180, y + 40, anchor="w",
                                text="（edge-tts 在线 → SAPI 离线降级 → 静默）",
                                fill=UI["paper_faint"], font=self.font(10))
        self.canvas.create_line(178, y + 64, 1100, y + 64, fill="#3f3b30", width=1)

        # 3) PTT 语音输入
        y = 368
        self.canvas.create_text(180, y + 12, anchor="w", text="PTT 语音输入（按住说话）",
                                fill=UI["paper_dim"], font=self.font(14, "bold"))
        self.draw_toggle(720, y - 6, cfg.ptt_enabled, self._toggle_pet_ptt)
        try:
            from pet.pet_voice import can_record
            mic_ok = can_record()
        except Exception:
            mic_ok = False
        mic_text = "麦克风：可用" if mic_ok else "麦克风：未检测到（PyAudio 缺失）"
        self.canvas.create_text(180, y + 40, anchor="w", text=mic_text,
                                fill=UI["gold_bright"] if mic_ok else UI["paper_faint"],
                                font=self.font(10))
        self.canvas.create_line(178, y + 64, 1100, y + 64, fill="#3f3b30", width=1)

        # 4) 今日用量
        y = 444
        self.canvas.create_text(180, y + 12, anchor="w", text="今日 GLM 调用",
                                fill=UI["paper_dim"], font=self.font(14, "bold"))
        used = cfg.get("daily_count", 0)
        limit = cfg.get("daily_limit", 50)
        self.canvas.create_text(720, y + 12, anchor="w",
                                text="%d / %d" % (used, limit),
                                fill=UI["gold_bright"], font=self.font(12))
        self.canvas.create_text(180, y + 40, anchor="w",
                                text="（无 Key 时本地知识库兜底，不消耗配额）",
                                fill=UI["paper_faint"], font=self.font(10))
        self.canvas.create_line(178, y + 64, 1100, y + 64, fill="#3f3b30", width=1)

        # 5) 提示
        self.canvas.create_text(180, 530, anchor="w",
                                text="提示：按 Q 键 / 点宠物 / HUD「笼宝」按钮可呼出对话框。",
                                fill=UI["paper_faint"], font=self.font(10))

        # 返回按钮
        self.draw_button(520, 606, 240, 50, "返回", self.close_overlay, primary=True)

    def _edit_pet_api_key(self) -> None:
        """弹出简单输入框让玩家填 API Key。"""
        import tkinter as tk
        from tkinter import simpledialog
        try:
            new_key = simpledialog.askstring(
                "GLM API Key", "请输入智谱 GLM API Key（留空清除）：",
                parent=self.root,
                initialvalue=self.pet_config.api_key,
                show="*")
            if new_key is None:
                return  # 取消
            new_key = new_key.strip()
            self.pet_config.set("api_key", new_key)
            self.pet_config.save()
        except Exception:
            pass
        # 重绘
        self.show_pet_settings()

    def _toggle_pet_voice(self) -> None:
        if self.pet_config is not None:
            self.pet_config.set("voice_enabled", not self.pet_config.voice_enabled)
        self.show_pet_settings()

    def _toggle_pet_ptt(self) -> None:
        if self.pet_config is not None:
            self.pet_config.set("ptt_enabled", not self.pet_config.ptt_enabled)
        self.show_pet_settings()

    def show_settings(self) -> "None":
        previous_mode = self.mode
        self.overlay = "settings"
        self.draw_overlay_base("设置", "shop_interior", "游玩偏好")
        self.draw_panel(200, 174, 1090, 650)
        self.canvas.create_text(280, 225, anchor="w", text="小游戏辅助", fill=(UI["paper_dim"]), font=(self.font(16, "bold")))
        assist = bool(self.state.get("assist_mode", True))
        self.draw_toggle(720, 207, assist, self.toggle_assist)
        self.canvas.create_line(278, 272, 990, 272, fill="#3f3b30", width=1)
        self.canvas.create_text(280, 310, anchor="w", text="文字速度", fill=(UI["paper_dim"]), font=(self.font(16, "bold")))
        current_speed = int(self.state.get("text_speed", 24))
        speeds = (('慢', 38), ('标准', 24), ('快', 12))
        x = 650
        for (label, value) in speeds:
            self.draw_button(x, 289, 96, 42, label, (lambda v=value: self.set_text_speed(v)), primary=(current_speed == value), compact=True)
            x += 96

        self.canvas.create_line(278, 358, 990, 358, fill="#3f3b30", width=1)
        self.canvas.create_text(280, 395, anchor="w", text="自动播放", fill=(UI["paper_dim"]), font=(self.font(16, "bold")))
        self.draw_toggle(720, 377, self.auto_mode, self.toggle_auto)
        self.canvas.create_line(278, 444, 990, 444, fill="#3f3b30", width=1)
        self.canvas.create_text(280, 480, anchor="w", text="全屏显示", fill=(UI["paper_dim"]), font=(self.font(16, "bold")))
        self.draw_toggle(720, 462, self.is_fullscreen, self.toggle_fullscreen)
        self.canvas.create_line(278, 516, 990, 516, fill="#3f3b30", width=1)
        self.canvas.create_text(280, 552, anchor="w", text="主题音乐", fill=(UI["paper_dim"]), font=(self.font(16, "bold")))
        self.draw_toggle(720, 534, self.bgm_enabled, self.toggle_bgm)
        close_command = self.show_main_menu if previous_mode == "menu" else self.close_overlay
        self.draw_button((WIDTH // 2 - 120), 600, 240, 50, "返回", close_command, primary=True)

    def toggle_assist(self) -> "None":
        self.state["assist_mode"] = not bool(self.state.get("assist_mode", True))
        self.show_settings()

    def set_text_speed(self, value: "int") -> "None":
        self.state["text_speed"] = value
        self.show_settings()

    def toggle_auto(self) -> "None":
        self.auto_mode = not self.auto_mode
        self.skip_mode = False
        if self.overlay == "settings":
            self.show_settings()
        elif self.mode == "story":
            if self.current_node_id:
                self.goto((self.current_node_id), apply_effects=False, record=False)

    def toggle_skip(self) -> "None":
        self.skip_mode = not self.skip_mode
        self.auto_mode = False
        if self.mode == "story":
            if self.current_node_id:
                self.goto((self.current_node_id), apply_effects=False, record=False)

    @staticmethod
    def _format_ts(ts: str) -> str:
        """把 ISO 时间戳压缩为 MM-DD HH:MM 以便在窄列中显示。"""
        if not ts:
            return ""
        try:
            dt = datetime.fromisoformat(ts)
            return dt.strftime("%m-%d %H:%M")
        except (ValueError, TypeError):
            return ts[:16].replace("T", " ")

    def show_save_overlay(self, is_load: "bool"=False, notice: "str"="") -> "None":
        self.overlay = "load" if is_load else "save"
        title = "读取存档" if is_load else "存档"
        kicker = "选择槽位读取" if is_load else "选择槽位保存"
        self.draw_overlay_base(title, "shop_interior", kicker)
        y = 175
        for slot in SaveManager.VALID_SLOTS:
            payload = self.save_manager.load(slot)
            name = self.slot_display_name(slot)
            self.draw_panel(90, y, 1190, y + 88)
            self.canvas.create_text(110, y + 14, anchor="nw", text=name, fill=(UI["gold_bright"]), font=(self.display_font(16, "bold")))
            if payload:
                ts = self._format_ts(payload.get("timestamp", ""))
                state = payload.get("state", {})
                node_id = state.get("node", "")
                recipes = state.get("recipes", [])
                summary = "%s · %d 张配方" % (node_id, len(recipes)) if node_id else "（空）"
                self.canvas.create_text(110, y + 50, anchor="nw", text=summary, fill=(UI["paper_dim"]), font=(self.font(13)), width=830)
                if ts:
                    self.canvas.create_text(1170, y + 14, anchor="ne", text=ts, fill=(UI["paper_faint"]), font=(self.font(11)))
            else:
                error = getattr(self.save_manager, 'load_errors', {}).get(slot)
                self.canvas.create_text(110, y + 50, anchor="nw", text=(error or "空槽位"), fill=(UI["paper_faint"]), font=(self.font(13)), width=830)
            if is_load:
                if payload:
                    self.draw_button(960, y + 46, 100, 36, "读取", (lambda s=slot: self.load_slot(s)))
                self.draw_button(1070, y + 46, 100, 36, "删除", (lambda s=slot: self.confirm_delete_slot(s, True)), danger=True)
            else:
                if slot != "auto":
                    self.draw_button(960, y + 46, 100, 36, "保存", (lambda s=slot: self.save_slot(s)))
                self.draw_button(1070, y + 46, 100, 36, "删除", (lambda s=slot: self.confirm_delete_slot(s, False)), danger=True)
            y += 104
        if notice:
            self.canvas.create_text((WIDTH // 2), y + 10, text=notice, fill=(UI["gold_bright"]), font=(self.font(13, "bold")))
        self.draw_button(1030, 640, 160, 42, "返回", (self.close_overlay), primary=True)

    def show_codex(self) -> "None":
        if self.mode != "story" or self.overlay:
            return
        self.overlay = "codex"
        self.draw_codex()

    def draw_codex(self) -> "None":
        categories = ('characters', 'locations', 'foods', 'recipes')
        visited = self.state.get("visited_nodes", [])
        total = sum((len(CODEX[cat]["entries"]) for cat in categories))
        unlocked = sum((1 for cat in categories for entry in CODEX[cat]["entries"] if entry.get("node") in visited))
        self.draw_overlay_base("城味图鉴", "shop_window", "把一座城，收进一笼")
        self.canvas.create_text(1180,
          86, anchor="e", text=("已收集 %d / %d" % (unlocked, total)),
          fill=(UI["gold_bright"]),
          font=(self.font(13, "bold")))
        # 分类标签（下移到 y=172，避开大标题）
        tab_y = 172
        tab_h = 38
        x = 80
        tab_w = 272
        for cat in categories:
            count = len(CODEX[cat]["entries"])
            got = sum((1 for entry in CODEX[cat]["entries"] if entry["node"] in visited))
            self.draw_button(x,
              tab_y,
              tab_w,
              tab_h,
              ("%s  %d/%d" % (CODEX[cat]["name"], got, count)),
              (lambda c=cat: self.set_codex_tab(c)),
              primary=(self.codex_tab == cat),
              font_size=14)
            x += tab_w + 14

        entries = CODEX[self.codex_tab]["entries"]
        per_page = 4
        page = max(0, min(self.codex_page, (len(entries) - 1) // per_page))
        self.codex_page = page
        page_entries = entries[page * per_page:(page + 1) * per_page]
        # 条目卡片（每张高 78，间距 10，从 y=230 开始，给底部分页留足空间）
        card_y = 230
        card_h = 78
        card_gap = 10
        for entry in page_entries:
            is_unlocked = bool(entry.get("node") and entry["node"] in visited)
            self.draw_panel(70, card_y, 1210, card_y + card_h)
            if is_unlocked:
                self.canvas.create_text(98, (card_y + 12), anchor="nw", text=(entry["name"]), fill=(UI["gold_bright"]), font=(self.font(14, "bold")))
                self.canvas.create_text(98, (card_y + 36), anchor="nw", text=(entry["desc"]), fill=(UI["paper_dim"]), font=(self.font(11)), width=1060)
            else:
                self.canvas.create_text(98, (card_y + 12), anchor="nw", text="？？？", fill=(UI["paper_faint"]), font=(self.font(14, "bold")))
                self.canvas.create_text(98, (card_y + 36), anchor="nw", text=(entry.get("hint", "尚未遇见 · 待后续章节")), fill="#6f6c63", font=(self.font(11)), width=1060)
            card_y += card_h + card_gap

        # 分页控件（最后一张卡片下方 18px 起，页码居中在两个按钮之间）
        if len(entries) > per_page:
            total_pages = (len(entries) + per_page - 1) // per_page
            self.draw_button(110, 588, 100, 32, "上一页", (self.codex_prev), disabled=(page == 0), font_size=12, compact=True)
            self.canvas.create_text(310, 604, text=("第 %d / %d 页" % (page + 1, total_pages)), fill=(UI["paper_faint"]), font=(self.font(12)))
            self.draw_button(380, 588, 100, 32, "下一页", (self.codex_next), disabled=(page >= total_pages - 1), font_size=12, compact=True)
        self.draw_button(1020, 648, 190, 44, "返回", (self.close_overlay), primary=True)

    def set_codex_tab(self, tab: "str") -> "None":
        self.codex_tab = tab
        self.codex_page = 0
        self.draw_codex()

    def codex_prev(self) -> "None":
        self.codex_page = max(0, self.codex_page - 1)
        self.draw_codex()

    def codex_next(self) -> "None":
        self.codex_page += 1
        self.draw_codex()

    # ============== 素材画影集 ==============
    def show_gallery(self) -> "None":
        """画影集：把所有素材 png 接入剧情线，作为 gallery_* 节点线性播放。"""
        if "gallery_entry" not in self._story:
            # 兜底：退回到之前的画廊 overlay
            self.overlay = "gallery"
            self.gallery_zoom = None
            self.draw_gallery()
            return
        self.mode = "story"
        self.goto("gallery_entry")

    def _gallery_files(self) -> "list":
        """返回当前 tab 下所有 PNG 文件名（已排序）。"""
        if self.gallery_tab == "backgrounds":
            folder = self.assets_dir  # assets/backgrounds
        else:
            folder = self.portraits_dir  # assets/portraits
        if not folder.is_dir():
            return []
        return sorted({p.name for p in folder.glob("*.png")})

    def draw_gallery(self) -> "None":
        # 缩放查看模式：单独显示一张图
        if self.gallery_zoom:
            self._draw_gallery_zoom()
            return
        files = self._gallery_files()
        per_page = 12  # 4 列 × 3 行
        total_pages = max(1, (len(files) + per_page - 1) // per_page)
        self.gallery_page = max(0, min(self.gallery_page, total_pages - 1))
        page = self.gallery_page
        page_files = files[page * per_page:(page + 1) * per_page]
        bg_key = "shop_interior" if self.gallery_tab == "backgrounds" else "shop_window"
        self.draw_overlay_base("素材画廊", bg_key, "一图一城，一笔一味")
        # 顶部统计
        self.canvas.create_text(1170, 84, anchor="e",
                                text=("共 %d 张" % len(files)),
                                fill=(UI["gold_bright"]),
                                font=(self.font(13, "bold")))
        # tab 切换
        tabs = (("背景图", "backgrounds"), ("立绘", "portraits"))
        x = 90
        for (label, key) in tabs:
            count = len(self._gallery_files_for(key))
            self.draw_button(x, 150, 250, 40,
                             ("%s  %d张" % (label, count)),
                             (lambda k=key: self.set_gallery_tab(k)),
                             primary=(self.gallery_tab == key),
                             font_size=14)
            x += 262
        # 网格：4 列 × 3 行，每格 280×145，间距 16
        cell_w, cell_h = 280, 145
        cols = 4
        start_x, start_y = 90, 212
        for idx, fname in enumerate(page_files):
            r, c = divmod(idx, cols)
            cx = start_x + c * (cell_w + 16)
            cy = start_y + r * (cell_h + 22)
            self._draw_gallery_cell(cx, cy, cell_w, cell_h, fname)
        # 翻页
        if total_pages > 1:
            self.canvas.create_text(360, 668,
                                     text=("第 %d / %d 页" % (page + 1, total_pages)),
                                     fill=(UI["paper_faint"]),
                                     font=(self.font(12)))
            self.draw_button(92, 650, 100, 36, "上一页",
                             self.gallery_prev, disabled=(page == 0),
                             font_size=12, compact=True)
            self.draw_button(404, 650, 100, 36, "下一页",
                             self.gallery_next,
                             disabled=(page >= total_pages - 1),
                             font_size=12, compact=True)
        self.draw_button(1020, 670, 190, 44, "返回",
                         self.close_overlay, primary=True)

    def _gallery_files_for(self, key) -> "list":
        folder = self.assets_dir if key == "backgrounds" else self.portraits_dir
        if not folder.is_dir():
            return []
        return sorted({p.name for p in folder.glob("*.png")})

    def _draw_gallery_cell(self, x, y, w, h, fname):
        """画一个素材缩略图格：底框 + 缩略图 + 文件名标签。"""
        tag = "gallery_cell_%s" % fname
        self.canvas.create_rectangle(x, y, x + w, y + h,
                                     fill=(UI["ink_panel"]),
                                     outline=(UI["gold_dark"]), width=1,
                                     tags=(tag,))
        # 加载缩略图
        folder = self.assets_dir if self.gallery_tab == "backgrounds" else self.portraits_dir
        path = folder / fname
        if path.exists():
            try:
                with Image.open(str(path)) as src:
                    img = src.convert("RGBA")
                    # 等比缩放到格内
                    scale = min((w - 12) / img.width, (h - 28) / img.height)
                    if scale > 0:
                        new_w = max(1, int(img.width * scale))
                        new_h = max(1, int(img.height * scale))
                        thumb = img.resize((new_w, new_h), RESAMPLE)
                        photo = ImageTk.PhotoImage(thumb)
                        # 保存引用防止 GC
                        if not hasattr(self, "_gallery_thumbs"):
                            self._gallery_thumbs = {}
                        self._gallery_thumbs[fname] = photo
                        self.canvas.create_image(x + w // 2, y + (h - 16) // 2,
                                                  anchor="center", image=photo,
                                                  tags=(tag,))
            except Exception:
                self.canvas.create_text(x + w // 2, y + h // 2,
                                         text="加载失败", fill=(UI["paper_faint"]),
                                         font=(self.font(11)), tags=(tag,))
        # 文件名标签
        self.canvas.create_text(x + 6, y + h - 12, anchor="nw",
                                 text=fname, fill=(UI["paper_dim"]),
                                 font=(self.font(9)), width=(w - 12),
                                 tags=(tag,))
        # 点击进入缩放查看
        self.canvas.tag_bind(tag, "<Button-1>",
                             lambda _e, f=fname: self._gallery_open_zoom(f))
        self.canvas.tag_bind(tag, "<Enter>",
                             lambda _e: self.canvas.configure(cursor="hand2"))
        self.canvas.tag_bind(tag, "<Leave>",
                             lambda _e: self.canvas.configure(cursor="arrow"))

    def _gallery_open_zoom(self, fname):
        self.gallery_zoom = (fname, self.gallery_tab)
        self.clear_canvas()
        self.draw_gallery()

    def _draw_gallery_zoom(self):
        fname, tab = self.gallery_zoom
        bg_key = "shop_interior" if tab == "backgrounds" else "shop_window"
        self.draw_overlay_base("素材画廊 · 详情", bg_key, fname)
        folder = self.assets_dir if tab == "backgrounds" else self.portraits_dir
        path = folder / fname
        # 画框
        panel_x1, panel_y1, panel_x2, panel_y2 = 200, 120, 1080, 620
        self.canvas.create_rectangle(panel_x1, panel_y1, panel_x2, panel_y2,
                                     fill=(UI["ink_panel"]),
                                     outline=(UI["gold_dark"]), width=2)
        if path.exists():
            try:
                with Image.open(str(path)) as src:
                    img = src.convert("RGBA")
                    max_w = panel_x2 - panel_x1 - 24
                    max_h = panel_y2 - panel_y1 - 60
                    scale = min(max_w / img.width, max_h / img.height, 1.0)
                    new_w = max(1, int(img.width * scale))
                    new_h = max(1, int(img.height * scale))
                    rendered = img.resize((new_w, new_h), RESAMPLE)
                    photo = ImageTk.PhotoImage(rendered)
                    if not hasattr(self, "_gallery_thumbs"):
                        self._gallery_thumbs = {}
                    self._gallery_thumbs["_zoom_"] = photo
                    cx = (panel_x1 + panel_x2) // 2
                    cy = panel_y1 + 30 + max_h // 2
                    self.canvas.create_image(cx, cy, anchor="center", image=photo)
                    # 尺寸信息
                    self.canvas.create_text(cx, panel_y2 - 24,
                                             text=("%s  (%dx%d)" % (fname, img.width, img.height)),
                                             fill=(UI["paper_dim"]),
                                             font=(self.font(11)))
            except Exception as e:
                self.canvas.create_text((panel_x1 + panel_x2) // 2,
                                         (panel_y1 + panel_y2) // 2,
                                         text=("加载失败: %s" % e),
                                         fill=(UI["paper_faint"]),
                                         font=(self.font(12)))
        # 返回按钮（返回列表）+ 关闭
        self.draw_button(820, 640, 120, 44, "返回列表",
                         self._gallery_close_zoom, font_size=12)
        self.draw_button(960, 640, 120, 44, "关闭画廊",
                         self.close_overlay, primary=True, font_size=12)

    def _gallery_close_zoom(self):
        self.gallery_zoom = None
        self.clear_canvas()
        self.draw_gallery()

    def set_gallery_tab(self, tab):
        self.gallery_tab = tab
        self.gallery_page = 0
        self.gallery_zoom = None
        self.clear_canvas()
        self.draw_gallery()

    def gallery_prev(self):
        if self.gallery_page > 0:
            self.gallery_page -= 1
            self.clear_canvas()
            self.draw_gallery()

    def gallery_next(self):
        self.gallery_page += 1
        self.clear_canvas()
        self.draw_gallery()

    def on_close(self) -> "None":
        self.stop_bgm()
        if self.mode == "story":
            if self.current_node_id:
                self.autosave()
        # 通知宠物助手取消心跳并清理 sprite
        pet = getattr(self, "pet", None)
        if pet is not None:
            try:
                pet.shutdown()
            except Exception:
                pass
        # 关掉宠物 worker 线程
        worker = getattr(self, "pet_worker", None)
        if worker is not None:
            try:
                worker.stop()
            except Exception:
                pass
        self.root.destroy()


def run_game(base_dir: "Path") -> "None":
    resource_dir = Path(getattr(sys, "_MEIPASS", base_dir))
    if getattr(sys, "frozen", False):
        local_app_data = os.environ.get("LOCALAPPDATA")
        writable_root = Path(local_app_data) if local_app_data else Path(sys.executable).resolve().parent
        save_dir = writable_root / "蒸笼江湖" / "第一章试玩版" / "saves"
    else:
        save_dir = base_dir / "saves"
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
        font_path = resource_dir / "assets" / "fonts" / "TsukuOldMin_康熙.ttf"
        if font_path.exists():
            try:
                ctypes.windll.gdi32.AddFontResourceExW(str(font_path), 0x10, 0)
            except Exception:
                pass

    root = tk.Tk()
    GameApp(root, resource_dir, save_dir)
    root.mainloop()