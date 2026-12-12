import json
import os
import shutil
import subprocess
from fractions import Fraction


PROBE_TIMEOUT_SECONDS = 30


def probe_metadata(source, mime_type):
    """加密前用 ffprobe 读明文媒体，只返回白名单里的容器/流参数（不含标签和画面内容）。

    source 是文件路径或媒体字节；任何失败都返回 None，调用方据此不输出 metadata。
    """
    try:
        ffprobe = shutil.which("ffprobe")
        if not ffprobe:
            return None

        is_bytes = isinstance(source, (bytes, bytearray))
        process = subprocess.run(
            [ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json",
             "pipe:0" if is_bytes else source],
            input=bytes(source) if is_bytes else None,
            capture_output=True,
            timeout=PROBE_TIMEOUT_SECONDS,
        )
        if process.returncode != 0:
            print(f"### MediaMetadata: ffprobe failed, metadata skipped: {process.stderr.decode(errors='replace').strip()}")
            return None

        size_bytes = len(source) if is_bytes else os.path.getsize(source)
        return _whitelist(json.loads(process.stdout), mime_type, size_bytes)
    except Exception as e:
        print(f"### MediaMetadata: probe error, metadata skipped: {e}")
        return None


def sequence_metadata(frames, fps):
    """动图（gif/webp）本质是视频序列，宽高/时长/帧率按源帧序列和 fps 算。

    ffprobe 读动图 webp 拿不到宽高和时长，gif 帧延时按 1/100 秒取整也会让时长和帧率偏离源视频。
    """
    height, width = frames[0].shape[:2]
    rate = Fraction(str(fps))
    return {
        "width": int(width),
        "height": int(height),
        "duration_seconds": round(len(frames) / fps, 6),
        "duration_scope": "file",
        "avg_frame_rate": f"{rate.numerator}/{rate.denominator}",
    }


def _whitelist(info, mime_type, size_bytes):
    streams = info.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    container = info.get("format") or {}

    meta = {
        "format": container.get("format_name"),
        "mime_type": mime_type,
        "size_bytes": _positive_int(size_bytes),
    }

    duration = _positive_float(container.get("duration"))
    if duration is not None:
        meta["duration_seconds"] = duration
        meta["duration_scope"] = "file"

    if video:
        meta["width"] = _positive_int(video.get("width"))
        meta["height"] = _positive_int(video.get("height"))
        meta["video_codec"] = video.get("codec_name")
        # 静态图 ffprobe 也会填默认帧率（如 25/1），只有带时长的媒体才输出帧率
        if duration is not None and video.get("avg_frame_rate") not in (None, "0/0"):
            meta["avg_frame_rate"] = video.get("avg_frame_rate")

    if audio:
        meta["audio_codec"] = audio.get("codec_name")
        meta["sample_rate"] = _positive_int(audio.get("sample_rate"))
        meta["channels"] = _positive_int(audio.get("channels"))

    return {key: value for key, value in meta.items() if value is not None}


def _positive_int(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    return number if number > 0 else None


def _positive_float(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number > 0 else None
