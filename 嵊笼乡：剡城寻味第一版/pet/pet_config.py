"""宠物系统配置存储 · M2。

读写 saves/pet_config.json，存 API Key、语音开关、TTS 音色等。
Key 不进 state（不进存档 JSON），单独存盘。
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

_DEFAULTS: "Dict[str, Any]" = {
    "api_key": "",
    "stt_backend": "zhipu",
    "tts_voice": "zh-CN-XiaoyiNeural",
    "voice_enabled": True,
    "ptt_enabled": False,
    "daily_limit": 50,
    "daily_count": 0,
    "daily_date": "",
    "first_run": True,
}


class PetConfig:
    def __init__(self, save_dir: "Path"):
        self.save_dir = save_dir
        self.save_dir.mkdir(parents=True, exist_ok=True)
        self._path = self.save_dir / "pet_config.json"
        self._data: "Dict[str, Any]" = dict(_DEFAULTS)
        self.load()

    def load(self):
        if self._path.exists():
            try:
                raw = json.loads(self._path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    for k, v in raw.items():
                        self._data[k] = v
            except Exception:
                pass
        # 补缺字段
        for k, v in _DEFAULTS.items():
            if k not in self._data:
                self._data[k] = v

    def save(self):
        try:
            self._path.write_text(
                json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except Exception:
            pass

    def get(self, key: str, default=None):
        return self._data.get(key, default if default is not None else _DEFAULTS.get(key))

    def set(self, key: str, value: "Any"):
        self._data[key] = value
        self.save()

    @property
    def api_key(self) -> str:
        return self._data.get("api_key", "")

    @property
    def has_key(self) -> bool:
        return bool(self._data.get("api_key", "").strip())

    @property
    def voice_enabled(self) -> bool:
        return self._data.get("voice_enabled", True)

    @property
    def ptt_enabled(self) -> bool:
        return self._data.get("ptt_enabled", False)

    @property
    def tts_voice(self) -> str:
        return self._data.get("tts_voice", "zh-CN-XiaoyiNeural")

    @property
    def first_run(self) -> bool:
        return self._data.get("first_run", True)

    def mark_first_run_done(self):
        self._data["first_run"] = False
        self.save()

    def mask_key(self) -> str:
        """掩码显示：sk-****XXXX。"""
        key = self.api_key
        if not key:
            return ""
        if len(key) <= 8:
            return key[:2] + "****"
        return key[:3] + "****" + key[-4:]

    def check_daily_limit(self) -> bool:
        """检查今日调用是否超限。"""
        import datetime
        today = datetime.date.today().isoformat()
        if self._data.get("daily_date") != today:
            self._data["daily_date"] = today
            self._data["daily_count"] = 0
            self.save()
        return self._data.get("daily_count", 0) < self._data.get("daily_limit", 50)

    def increment_daily(self):
        self._data["daily_count"] = self._data.get("daily_count", 0) + 1
        self.save()
