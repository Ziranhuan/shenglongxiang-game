"""小笼包宠物助手 · 包入口。

对外只暴露 PetAssistant 主门面类，引擎只需 `from pet import PetAssistant`。
内部按 milestone 逐步扩展：M1 仅渲染/拖拽/tick；M2 加对话框/知识库/GLM；
M3 加 edge-tts/PTT；M4 加剧情触发提示。
"""
from .pet_core import PetAssistant
from .pet_dialog import PetDialog

__all__ = ["PetAssistant", "PetDialog"]
