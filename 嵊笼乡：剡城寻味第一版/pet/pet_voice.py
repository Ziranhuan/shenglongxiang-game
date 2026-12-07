"""笼宝语音模块 · M3。

TTS：edge-tts（在线）→ SAPI（Windows 内置，离线降级）→ 静默（仅文字气泡）。
STT：PyAudio 录音 → 智谱 GLM-ASR 识别（有 Key 时）。
所有 IO 在 worker 线程中执行。
"""
from __future__ import annotations

import hashlib
import os
import tempfile
import wave
from pathlib import Path
from typing import Optional

# 检测可用模块
try:
    import pyaudio
    _HAS_PYAUDIO = True
except Exception:
    _HAS_PYAUDIO = False

try:
    import edge_tts
    _HAS_EDGE_TTS = True
except Exception:
    _HAS_EDGE_TTS = False

try:
    import pygame
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.mixer.init()
    _HAS_PYGAME = True
except Exception:
    _HAS_PYGAME = False


# ===== TTS =====

def tts_synthesize(text: str, voice: str, cache_dir: "Path") -> "Optional[str]":
    """合成语音到 mp3 文件，返回文件路径。失败返回 None。
    在 worker 线程中调用。
    """
    if not text or not text.strip():
        return None

    # edge-tts 优先
    if _HAS_EDGE_TTS:
        try:
            return _edge_tts_synthesize(text, voice, cache_dir)
        except Exception:
            pass

    # SAPI 降级（Windows 内置，不生成文件，直接播放）
    _sapi_speak(text)
    return None


def _edge_tts_synthesize(text: str, voice: str, cache_dir: "Path") -> "Optional[str]":
    cache_dir.mkdir(parents=True, exist_ok=True)
    # 缓存：同文本同 voice 不重复合成
    key_str = text + "|" + voice
    fname = hashlib.md5(key_str.encode("utf-8")).hexdigest() + ".mp3"
    mp3_path = cache_dir / fname
    if mp3_path.exists():
        return str(mp3_path)

    import asyncio

    async def _gen():
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(str(mp3_path))

    asyncio.run(_gen())
    if mp3_path.exists() and mp3_path.stat().st_size > 0:
        return str(mp3_path)
    return None


def _sapi_speak(text: str):
    """Windows SAPI 本地朗读（不生成文件，直接播放）。"""
    try:
        import win32com.client
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        speaker.Speak(text)
    except Exception:
        pass


def play_mp3(mp3_path: str):
    """在游戏内静默播放 mp3（pygame.mixer，不弹出系统播放器）。在 worker 线程中调用。"""
    if not mp3_path or not os.path.exists(mp3_path):
        return
    if _HAS_PYGAME:
        try:
            import pygame
            pygame.mixer.music.load(mp3_path)
            pygame.mixer.music.set_volume(0.9)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                import time
                time.sleep(0.05)
            return
        except Exception:
            pass
    # 兜底：winsound 播 WAV（edge-tts 失败走 SAPI 时本来就不生成文件，不会走到这里）
    try:
        import winsound
        winsound.PlaySound(mp3_path, winsound.SND_FILENAME)
    except Exception:
        pass


# ===== STT（语音识别）=====

def can_record() -> bool:
    """是否支持录音（PyAudio 可用）。"""
    return _HAS_PYAUDIO


def record_audio(duration_sec: float = 5.0, sample_rate: int = 16000) -> "Optional[bytes]":
    """录制音频，返回 WAV 格式 bytes。在 worker 线程中调用。
    duration_sec: 最大录音时长。
    """
    if not _HAS_PYAUDIO:
        return None

    try:
        pa = pyaudio.PyAudio()
        chunk = 1024
        frames = []
        stream = pa.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=sample_rate,
            input=True,
            frames_per_buffer=chunk,
        )
        import time
        start = time.time()
        while time.time() - start < duration_sec:
            try:
                data = stream.read(chunk, exception_on_overflow=False)
                frames.append(data)
            except Exception:
                break
        stream.stop_stream()
        stream.close()
        pa.terminate()

        if not frames:
            return None

        # 转 WAV bytes
        buf = tempfile.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(pa.get_sample_size(pyaudio.paInt16))
            wf.setframerate(sample_rate)
            wf.writeframes(b"".join(frames))
        return buf.getvalue()
    except Exception:
        return None


def transcribe(wav_bytes: bytes, api_key: str, stt_backend: str = "zhipu") -> str:
    """语音识别：wav bytes → 文本。在 worker 线程中调用。
    有 API Key → 智谱 GLM-ASR。
    无 API Key → 返回空字符串（提示用文字输入）。
    """
    if not wav_bytes:
        return ""
    if not api_key or not api_key.strip():
        return ""
    if not _HAS_REQUESTS:
        return ""

    if stt_backend == "zhipu":
        return _zhipu_asr(wav_bytes, api_key)
    return ""


def _zhipu_asr(wav_bytes: bytes, api_key: str) -> str:
    """智谱 GLM-ASR 语音识别。"""
    try:
        import base64
        audio_b64 = base64.b64encode(wav_bytes).decode("utf-8")
        url = "https://open.bigmodel.cn/api/paas/v4/audio/transcriptions"
        headers = {
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "model": "glm-asr",
            "audio": audio_b64,
            "format": "wav",
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            text = data.get("text", "")
            return text.strip() if text else ""
        return ""
    except Exception:
        return ""
