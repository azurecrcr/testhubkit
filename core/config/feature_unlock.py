"""功能解锁密码（RAG / 内网预设 / 工具锁 / 提示词投稿）。

真实密码只放环境变量 FEATURE_UNLOCK_PASSWORD，禁止写进前端或仓库明文。
"""

import os

_ENV_KEY = "FEATURE_UNLOCK_PASSWORD"
_ENV_KEY_ALT = "PROMPT_ADD_PASSWORD"


def get_feature_unlock_password():
    pwd = (os.environ.get(_ENV_KEY) or "").strip()
    if pwd:
        return pwd
    return (os.environ.get(_ENV_KEY_ALT) or "").strip()


def feature_unlock_password_configured():
    return bool(get_feature_unlock_password())


def verify_feature_unlock_password(candidate):
    expected = get_feature_unlock_password()
    if not expected:
        return False
    return str(candidate or "").strip() == expected
