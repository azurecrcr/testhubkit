"""图片与音频：对外从本子包根导入即可。"""

from core.services.media.image_converter_service import convert_image_format
from core.services.media.image_sizer_service import resize_image_to_target

try:
    from core.services.media.audio_generator_service import (
        SUPPORTED_AUDIO_FORMATS,
        VOICE_AUTO,
        generate_audio_from_text,
        list_voice_options,
        resolve_voice_for_text,
    )
except ImportError:  # pydub/audioop 不可用时跳过音频能力
    SUPPORTED_AUDIO_FORMATS = ()
    VOICE_AUTO = "auto"

    def generate_audio_from_text(*args, **kwargs):
        raise RuntimeError("audio generation unavailable: pydub/audioop missing")

    def list_voice_options(*args, **kwargs):
        return []

    def resolve_voice_for_text(*args, **kwargs):
        return VOICE_AUTO


__all__ = [
    "SUPPORTED_AUDIO_FORMATS",
    "VOICE_AUTO",
    "convert_image_format",
    "generate_audio_from_text",
    "list_voice_options",
    "resolve_voice_for_text",
    "resize_image_to_target",
]
