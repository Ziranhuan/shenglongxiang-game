"""笼宝剧情提示元数据 · M4。

为关键剧情节点（卡关点、选择题、小游戏入口）预置"软提示"——只给文化背景，
不透露答案或正确选项。PetAssistant.on_node_change 调用 get_hint(node_id) 取提示，
按需在气泡里弹出（玩家停留 >15s 自动触发，或点宠物主动询问）。

格式：HINTS[node_id] = {
    "keyword": "小笼包",        # KB 检索关键词（无 Key 时本地兜底）
    "soft": "短句",              # 直接显示的软提示（覆盖 KB 检索结果）
    "delay_sec": 15.0,           # 停留多少秒后弹出（None=不自动，需玩家主动问）
}
"""
from __future__ import annotations

from typing import Optional, Dict, Any


HINTS: Dict[str, Dict[str, Any]] = {
    # ===== 第一章：第一笼包子（__action 为首章转换后的实际小游戏节点） =====
    "s1_game__action": {
        "keyword": "小笼包",
        "soft": "第一笼先别急。看清这一段的操作提示，稳稳落手；做得不齐，也能从结果里看看下一次怎么改。",
        "delay_sec": 18.0,
    },
    "s3_game__action": {
        "keyword": "面皮",
        "soft": "制皮讲究中间能承住馅、边缘方便收口。先看清画面给你的目标，再动手试一遍。",
        "delay_sec": 12.0,
    },

    # ===== 第二章：会打招呼的包子 =====
    "z2_2A_001": {
        "keyword": "小笼包",
        "soft": "先听听迟迟怎么形容这一口。做的人在看形状，吃的人也许在意的是另一件事。",
        "delay_sec": 15.0,
    },
    "z2_2B_intro": {
        "keyword": "豆腐包",
        "soft": "同样一张老面皮，换一种馅就有一种味道。连连看先记住翻过的食材，别急着连点。",
        "delay_sec": 15.0,
    },
    "z2_2C_001": {
        "keyword": "小笼包",
        "soft": "露了馅，小满先看见的是缺口。迟迟会看见什么？听完她的话，再下结论。",
        "delay_sec": 18.0,
    },
    "z2_2E_intro": {
        "keyword": "小笼包",
        "soft": "先听清这句证词坚持的标准，再回想迟迟真正喜欢的东西。证物的意思，比名字更要紧。",
        "delay_sec": 15.0,
    },

    # ===== 第三章：墨韵传承 =====
    "z3_s1_game": {
        "keyword": "竹编",
        "soft": "编笼圈先看篾条怎样相互压住，再照着步骤稳稳来。手艺要靠一遍遍看、一遍遍练。",
        "delay_sec": 18.0,
    },
    "z3_taste_game": {
        "keyword": "嵊州小吃",
        "soft": "阿婆给的每道味道都有线索。先分清酸甜、咸鲜和口感，再想起你在城里见过的吃食。",
        "delay_sec": 18.0,
    },
    "z3_s5_game": {
        "keyword": "小笼包",
        "soft": "一笼四艺——竹篾、越剧、书法、面艺，现在要在同一笼包子里互相托住。把前面练过的手法慢慢接起来。",
        "delay_sec": 20.0,
    },

    # ===== 第四章：手上有一把尺 =====
    "z4_s2_game": {
        "keyword": "竹编",
        "soft": "削竹篾先求稳，别急着一下做成。爷爷也说过，外公当年削断了许多根，第二天还是来了。",
        "delay_sec": 18.0,
    },
    "z4_s4_intro": {
        "keyword": "蒸笼",
        "soft": "看看尺寸单、竹片和旧物上的字。一个人不肯说出口的惦记，有时已经留在这些东西上了。",
        "delay_sec": 15.0,
    },

    # ===== 第五章：共富园的温度 =====
    "z5_s3_game": {
        "keyword": "揉面",
        "soft": "赵叔第一次亲手练。先把这一遍做完，再看面团和褶口的变化；比上一只稳一点，也是进步。",
        "delay_sec": 18.0,
    },
    "z5_s4_game": {
        "keyword": "老面",
        "soft": "水温、引子和醒发要一起看。每一步都留意面团的反应，不合适就记下来，下一回再调整。",
        "delay_sec": 15.0,
    },

    # ===== 第六章：无法割舍的一切 =====
    "z6_puzzle": {
        "keyword": "外公日记",
        "soft": "按小满找到线索的先后回想，不是按按钮的位置。先想起那位尝过第一笼包子的人，再往后接；放错了也能继续试。",
        "delay_sec": 20.0,
    },
}


# 默认提示（节点不在 HINTS 时用）
DEFAULT_HINT_DELAY_SEC = 20.0


def get_hint(node_id: str) -> Optional[Dict[str, Any]]:
    """取该节点的提示配置。无则返回 None（不弹提示）。"""
    return HINTS.get(node_id)


def get_hint_delay(node_id: str) -> Optional[float]:
    """取自动弹出延迟（秒）；None 表示不自动弹。"""
    h = HINTS.get(node_id)
    if h is None:
        return None
    return h.get("delay_sec")


def get_hint_text(node_id: str) -> Optional[str]:
    """取提示文本（soft 优先，否则返回 None 让调用方走 KB 兜底）。"""
    h = HINTS.get(node_id)
    if h is None:
        return None
    return h.get("soft")


def get_hint_keyword(node_id: str) -> Optional[str]:
    """取该节点的 KB 检索关键词（用于无 soft 时本地 KB 兜底）。"""
    h = HINTS.get(node_id)
    if h is None:
        return None
    return h.get("keyword")
