"""笼宝对话大脑 · M2。

有 API Key → 智谱 GLM-4-Flash 在线对话（KB 检索注入 system prompt）。
无 API Key → 本地 KB 关键词匹配兜底回答。
所有 IO 在 worker 线程中执行，主线程通过 on_done 回调更新 UI。
"""
from __future__ import annotations

from typing import Optional

import shengzhou_food_kb as kb


class PetBrain:
    def __init__(self, config):
        self.config = config
        self._history: "list[tuple[str, str]]" = []  # (user, reply) 最近 3 轮
        self._node_context: str = ""  # 当前剧情节点摘要

    def set_node_context(self, node_id: str, speaker: str, text_preview: str, choice_prompt: str = ""):
        """剧情节点变化时调用，提供上下文给 GLM（不附 options 避免漏答案）。"""
        ctx = "当前剧情节点: %s\n说话人: %s\n对白前200字: %s" % (node_id, speaker, text_preview[:200])
        if choice_prompt:
            ctx += "\n当前选择题: %s（注意：不要透露答案选项文字）" % choice_prompt[:100]
        self._node_context = ctx

    def ask(self, user_text: str) -> str:
        """同步调用（在 worker 线程中执行）。返回笼宝的回答文本。"""
        if not user_text or not user_text.strip():
            return "嘿嘿，你说话呀，俺热乎着呢！"

        # 有 API Key → 走 GLM
        if self.config.has_key and self.config.check_daily_limit():
            try:
                reply = self._ask_glm(user_text)
                self._history.append((user_text, reply))
                if len(self._history) > 3:
                    self._history = self._history[-3:]
                self.config.increment_daily()
                return reply
            except Exception as e:
                # GLM 异常 → 回退本地
                pass

        # 无 Key 或 GLM 失败 → 本地兜底
        reply = kb.local_faq_match(user_text)
        self._history.append((user_text, reply))
        if len(self._history) > 3:
            self._history = self._history[-3:]
        return reply

    def _ask_glm(self, user_text: str) -> str:
        """调用智谱 GLM-4-Flash。"""
        try:
            from zhipuai import ZhipuAI
        except ImportError:
            raise RuntimeError("zhipuai not installed")

        client = ZhipuAI(api_key=self.config.api_key)

        # 组装 system prompt
        kb_results = kb.search(user_text, topk=3)
        kb_text = ""
        if kb_results:
            kb_text = "\n\n【嵊州小吃知识库参考】\n"
            for item in kb_results:
                kb_text += "名称: %s\n简介: %s\n特色: %s\n文化: %s\n要点: %s\n\n" % (
                    item["name"], item["intro"], item["features"],
                    item["cultural_bg"][:100], "、".join(item["key_facts"]))

        system_prompt = kb.PET_PERSONA
        if kb_text:
            system_prompt += kb_text
        if self._node_context:
            system_prompt += "\n\n【当前剧情上下文】\n" + self._node_context

        # 组装 messages
        messages = [{"role": "system", "content": system_prompt}]
        for (prev_user, prev_reply) in self._history[-3:]:
            messages.append({"role": "user", "content": prev_user})
            messages.append({"role": "assistant", "content": prev_reply})
        messages.append({"role": "user", "content": user_text})

        response = client.chat.completions.create(
            model="glm-4-flash",
            messages=messages,
            max_tokens=300,
            temperature=0.8,
        )
        reply = response.choices[0].message.content.strip()
        return reply if reply else "嘿嘿……俺走神了，再说一遍？"

    def get_hint(self, node_id: str) -> "Optional[str]":
        """卡关时生成软提示（不给答案，只给文化背景）。"""
        # 根据 node_id 关键词检索 KB
        keyword = node_id.replace("_", "").replace("qa", "").replace("s1", "").replace("s2", "")
        if not keyword:
            keyword = "嵊州"
        results = kb.search(keyword, topk=1)
        if results:
            item = results[0]
            return "嘿嘿，俺给你提个醒——%s %s" % (item["intro"][:50], item["cultural_bg"][:60])
        return None
