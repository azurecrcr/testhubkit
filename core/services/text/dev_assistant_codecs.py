"""URL / 时间戳 / 文本 Diff 等开发助手工具（独立实现，不改动 JSON/Base64）。"""

from __future__ import annotations

import re
from datetime import datetime
from difflib import SequenceMatcher
from typing import Any, Dict, List, Tuple
from urllib.parse import quote, quote_plus, unquote, unquote_plus

_DT_PATTERNS = (
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y/%m/%d %H:%M:%S",
    "%Y/%m/%d %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M:%S.%f",
    "%Y-%m-%d",
)


def convert_url_codec(action: str, text: str, plus: bool = False) -> str:
    """URL 百分号编解码。action: encode | decode。"""
    raw = text if text is not None else ""
    act = (action or "encode").strip().lower()
    if act == "encode":
        if plus:
            return quote_plus(raw, encoding="utf-8", errors="strict")
        # 等价于 JS encodeURIComponent 常用安全字符集
        return quote(raw, safe="-_.!~*'()", encoding="utf-8", errors="strict")
    if act == "decode":
        if plus:
            return unquote_plus(raw, encoding="utf-8", errors="replace")
        return unquote(raw, encoding="utf-8", errors="replace")
    raise ValueError("action 仅支持 encode 或 decode")


def _resolve_ms(value: str, unit: str) -> int:
    s = (value or "").strip()
    if not s:
        raise ValueError("请输入时间戳")
    if not re.fullmatch(r"-?\d+", s):
        raise ValueError("时间戳必须是整数")
    n = int(s)
    u = (unit or "auto").strip().lower()
    if u == "s":
        return n * 1000
    if u == "ms":
        return n
    # auto: 10 位按秒，13 位按毫秒；其它按绝对值量级推断
    abs_n = abs(n)
    digits = len(str(abs_n))
    if digits <= 10:
        return n * 1000
    if digits >= 13:
        return n
    # 11-12 位：按毫秒处理（兼容部分系统）
    return n


def _parse_datetime_local(value: str) -> datetime:
    s = (value or "").strip()
    if not s:
        raise ValueError("请输入日期时间")
    for fmt in _DT_PATTERNS:
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise ValueError("日期格式无效，请使用例如 2026-05-24 12:00:00")


def _format_datetime_local(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def convert_timestamp_codec(action: str, value: str, unit: str = "auto") -> Dict[str, Any]:
    """Unix 时间戳与本地日期互转。action: to_datetime | to_timestamp。"""
    act = (action or "to_datetime").strip().lower()
    if act == "to_datetime":
        ms = _resolve_ms(value, unit)
        dt = datetime.fromtimestamp(ms / 1000.0)
        sec = ms // 1000
        return {
            "datetime": _format_datetime_local(dt),
            "seconds": sec,
            "milliseconds": ms,
        }
    if act == "to_timestamp":
        dt = _parse_datetime_local(value)
        sec = int(dt.timestamp())
        ms = sec * 1000
        return {
            "datetime": _format_datetime_local(dt),
            "seconds": sec,
            "milliseconds": ms,
        }
    raise ValueError("action 仅支持 to_datetime 或 to_timestamp")


def _merge_segments(segments: List[Dict[str, str]]) -> List[Dict[str, str]]:
    if not segments:
        return []
    out: List[Dict[str, str]] = []
    for seg in segments:
        text = seg.get("text") or ""
        typ = seg.get("type") or "equal"
        if not text:
            continue
        if out and out[-1]["type"] == typ:
            out[-1]["text"] += text
        else:
            out.append({"type": typ, "text": text})
    return out


def compute_text_char_diff(
    left: str, right: str, ignore_whitespace: bool = False
) -> Dict[str, Any]:
    """逐字 Diff，返回前端所需 left/right/unified segments 与 stats。"""
    a = left if left is not None else ""
    b = right if right is not None else ""
    if ignore_whitespace:
        a = re.sub(r"\s+", "", a)
        b = re.sub(r"\s+", "", b)

    sm = SequenceMatcher(a=a, b=b, autojunk=False)
    left_segments: List[Dict[str, str]] = []
    right_segments: List[Dict[str, str]] = []
    unified_segments: List[Dict[str, str]] = []
    removed = added = unchanged = 0

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        a_part = a[i1:i2]
        b_part = b[j1:j2]
        if tag == "equal":
            if a_part:
                left_segments.append({"type": "equal", "text": a_part})
                right_segments.append({"type": "equal", "text": b_part})
                unified_segments.append({"type": "equal", "text": a_part})
                unchanged += len(a_part)
        elif tag == "delete":
            if a_part:
                left_segments.append({"type": "delete", "text": a_part})
                unified_segments.append({"type": "delete", "text": a_part})
                removed += len(a_part)
        elif tag == "insert":
            if b_part:
                right_segments.append({"type": "insert", "text": b_part})
                unified_segments.append({"type": "insert", "text": b_part})
                added += len(b_part)
        elif tag == "replace":
            if a_part:
                left_segments.append({"type": "delete", "text": a_part})
                unified_segments.append({"type": "delete", "text": a_part})
                removed += len(a_part)
            if b_part:
                right_segments.append({"type": "insert", "text": b_part})
                unified_segments.append({"type": "insert", "text": b_part})
                added += len(b_part)

    return {
        "left_segments": _merge_segments(left_segments),
        "right_segments": _merge_segments(right_segments),
        "unified_segments": _merge_segments(unified_segments),
        "stats": {
            "removed": removed,
            "added": added,
            "unchanged": unchanged,
        },
    }
