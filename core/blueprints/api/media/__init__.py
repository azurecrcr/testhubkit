"""多媒体相关 API：图片与音频路由。"""

from __future__ import annotations

from flask import Blueprint

from . import format_converter, image_sizer


def register_routes(bp: Blueprint) -> None:
    image_sizer.register_routes(bp)
    format_converter.register_routes(bp)
    # 音频依赖 pydub/audioop；缺失时跳过，避免整站 create_app 失败
    try:
        from . import audio

        audio.register_routes(bp)
    except ImportError:
        pass
