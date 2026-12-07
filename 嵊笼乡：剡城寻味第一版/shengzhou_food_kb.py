"""嵊州小吃本地知识库 · M2。

供笼宝（PetAssistant）的 pet_brain.py 检索，在没有 GLM API Key 时做关键词匹配兜底回答。

检索策略：
1. alias 完全命中 → 直接返回该条目
2. 否则按字符 bigram 重叠数取 topk
3. 空命中返回 [] 让调用方自由回答
"""
from __future__ import annotations

KB = [
    {
        "name": "嵊州小笼包",
        "aliases": ["小笼包", "小笼", "包子", "肉包", "笼包"],
        "intro": "嵊州小笼包是嵊州最具代表性的小吃，用老面发酵不加泡打粉，皮薄馅大汤汁鲜。",
        "features": "老面发酵、七褶收口、现包现蒸不隔夜，皮薄如纸，咬破后一包热汤。",
        "cultural_bg": "嵊州小笼包历史悠久，讲究「老面」传承——上辈留下的面种代代续，是嵊州人做包子的灵魂。七褶收口象征「七星聚会」，外公那辈人管这叫「收口如花」。",
        "key_facts": ["老面发酵不加泡打粉", "七褶收口", "现包现蒸不隔夜", "皮薄兜汤"],
    },
    {
        "name": "嵊州榨面",
        "aliases": ["榨面", "面", "早面", "嵊州面"],
        "intro": "嵊州榨面是嵊州非遗小吃，纯手工榨制，细如银丝，爽滑不烂。",
        "features": "用早米浸泡磨浆压榨成条，晒干后下汤煮食，汤里卧蛋加葱花，是嵊州人的晨起底味。",
        "cultural_bg": "榨面在嵊州有数百年历史，「榨」是压榨工艺——米浆装入布袋压去水分再过榨床。嵊州人婚丧嫁娶、待客送礼都少不了榨面。",
        "key_facts": ["纯手工榨制", "细如银丝", "爽滑不烂", "嵊州非遗"],
    },
    {
        "name": "陈氏炖鸭",
        "aliases": ["炖鸭", "陈鸭", "老鸭", "嵊州鸭"],
        "intro": "陈氏炖鸭是嵊州名菜，色泽红亮，肉质酥烂，香气扑鼻。",
        "features": "选本地老鸭，砂锅文火慢炖数小时，皮烂肉酥骨脱，连汤带肉一勺入口。",
        "cultural_bg": "陈氏炖鸭传承百年，讲究「三炖三焖」——大火烧开转文火炖、焖、再炖再焖。旧时嵊州大户待客桌上必有一只炖鸭。",
        "key_facts": ["砂锅文火慢炖", "色泽红亮", "肉质酥烂", "三炖三焖"],
    },
    {
        "name": "嵊州麦禾",
        "aliases": ["麦禾", "麦糕", "麦饼"],
        "intro": "嵊州麦禾是嵊州传统面食，外脆内软，馅料丰富。",
        "features": "面团摊薄铺上梅干菜肉末或土豆丝，对折油煎至两面金黄，切成块吃。",
        "cultural_bg": "麦禾是嵊州人的便携早餐，旧时挑担走街串巷叫卖。梅干菜配猪肉是经典口味，吃一口满嘴焦香。",
        "key_facts": ["外脆内软", "油煎两面金黄", "梅干菜肉馅", "便携早餐"],
    },
    {
        "name": "嵊州豆腐包",
        "aliases": ["豆腐包", "豆腐馒头", "素包"],
        "intro": "嵊州豆腐包是嵊州特色小吃，嫩豆腐做馅，蒸出来兜着一包鲜汤。",
        "features": "内酯嫩豆腐切丁拌入葱花香油做馅，面皮包好后上笼蒸，皮薄到能看见里头的白。",
        "cultural_bg": "豆腐包是嵊州小笼的姊妹篇——同样的老面皮，换上豆腐馅，讲究「皮薄见馅，馅中见汤」。素食者尤爱。",
        "key_facts": ["嫩豆腐做馅", "兜着一包鲜汤", "皮薄见馅", "素食友好"],
    },
    {
        "name": "嵊州烤饺",
        "aliases": ["烤饺", "锅贴", "煎饺"],
        "intro": "嵊州烤饺是嵊州街头小吃，底脆皮薄，肉馅鲜嫩。",
        "features": "平底锅油煎底部金黄酥脆，上面蒸气焖熟皮馅，一口下去底脆顶软。",
        "cultural_bg": "烤饺在嵊州夜市和早摊都能见到，讲究「一面煎一面蒸」——锅底淋面糊水盖上盖，水煎干后底壳金黄。",
        "key_facts": ["底脆皮薄", "一面煎一面蒸", "肉馅鲜嫩", "金黄酥脆"],
    },
    {
        "name": "嵊州春饼",
        "aliases": ["春饼", "薄饼", "卷饼"],
        "intro": "嵊州春饼薄如蝉翼，卷万物而食，是嵊州人的便携早餐。",
        "features": "面糊在热鏊上一抹即成薄饼，卷上油条、榨面、土豆丝或笋丁肉末，一口咬下去什么都有。",
        "cultural_bg": "春饼在嵊州有「卷天下」的说法——什么都能往里卷。旧时赶集的人揣两张春饼当午饭，方便实在。",
        "key_facts": ["薄如蝉翼", "卷万物而食", "热鏊一抹即成", "便携早餐"],
    },
    {
        "name": "嵊州炒年糕",
        "aliases": ["炒年糕", "年糕", "嵊州糕"],
        "intro": "嵊州炒年糕是嵊州家常小吃，年糕软糯入味，配菜丰富。",
        "features": "本地水磨年糕切条，配冬笋丝、肉丝、豆腐干丝翻炒，加高汤略焖收汁，软糯不粘。",
        "cultural_bg": "嵊州炒年糕讲究「先炒后焖」——大火炒香配菜再下年糕，淋高汤盖上盖焖两分钟，年糕吸饱汤汁又不烂。",
        "key_facts": ["水磨年糕", "先炒后焖", "软糯入味", "配冬笋肉丝"],
    },
]

# 通用兜底回答（没有命中 KB 时用）
FALLBACK_REPLIES = [
    "这个俺也不太清楚……不过嵊州好吃的可多了！你问问小笼包、榨面、炖鸭、豆腐包？",
    "嘿嘿，俺笼宝就知道吃的，这个还真没研究过。你要不要问问嵊州的小笼包是怎么做的？",
    "俺虽然是小笼包变的，但这个真难倒俺了。要不你问问嵊州榨面？那可是非遗！",
    "这个俺答不上来……但俺知道嵊州有八样小吃：小笼包、榨面、炖鸭、麦禾、豆腐包、烤饺、春饼、炒年糕！",
]

# 角色人设（注入到 GLM system prompt 或本地回复用）
PET_PERSONA = """你是「笼宝」，一只刚出笼的小笼包宠物助手。你圆滚滚的、热气腾腾，性格嘴贫热心、带嵊州本地口吻。
你的任务是帮玩家了解嵊州小吃文化，在玩家卡关时给软提示（只给背景不说答案）。
说话风格：第一人称「俺」，偶尔带「嘿嘿」「热乎着呢」之类的口头禅，简短亲切，不啰嗦。
你绝不说出剧情选择题的正确选项文字，只给文化背景。
如果玩家问的不是嵊州小吃相关，可以友善地把话题引回嵊州美食。"""


def _char_bigrams(text: str) -> set:
    """取字符串的所有连续2-gram（中文按字）。"""
    cleaned = text.replace(" ", "").replace("？", "").replace("?", "")
    if len(cleaned) < 2:
        return {cleaned} if cleaned else set()
    return {cleaned[i:i + 2] for i in range(len(cleaned) - 1)}


def search(query: str, topk: int = 3) -> list:
    """检索知识库：① alias 完全命中直接返回 ② 否则按 bigram 重叠数取 topk ③ 空命中返回 []。"""
    if not query or not query.strip():
        return []
    q = query.strip()

    # ① alias 完全命中
    for item in KB:
        if q in item["aliases"] or q == item["name"]:
            return [item]

    # ② bigram 重叠
    q_bigrams = _char_bigrams(q)
    scored = []
    for item in KB:
        all_text = item["name"] + "".join(item["aliases"]) + item["intro"] + item["features"] + item["cultural_bg"]
        item_bigrams = _char_bigrams(all_text)
        overlap = len(q_bigrams & item_bigrams)
        if overlap > 0:
            scored.append((overlap, item))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for (_, item) in scored[:topk]]


def local_faq_match(query: str) -> str:
    """无 API Key 时的本地兜底回答。命中 KB 则拼简介+特色+文化背景，否则返回 FALLBACK。"""
    import random as _r
    results = search(query, topk=1)
    if not results:
        return _r.choice(FALLBACK_REPLIES)
    item = results[0]
    reply = "嘿嘿！你问的是【%s】吧？%s %s %s" % (
        item["name"],
        item["intro"],
        item["features"],
        item["cultural_bg"][:80] + "……" if len(item["cultural_bg"]) > 80 else item["cultural_bg"],
    )
    return reply
