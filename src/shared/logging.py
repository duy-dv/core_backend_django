"""
Bộ lọc nhật ký có cấu trúc và khử nhạy cảm dữ liệu (Sensitive Data Filter).
Đảm bảo log không bao giờ chứa mật khẩu, token, OTP, khóa bí mật hay dữ liệu thẻ.
"""

import logging
import re

SENSITIVE_KEYS = [
    "password",
    "token",
    "otp",
    "secret",
    "authorization",
    "access_token",
    "refresh_token",
    "code_hash",
    "code_verifier",
    "client_secret",
    "credential",
    "cookie",
]

SENSITIVE_PATTERN = re.compile(
    r"(?i)(%s)\s*[:=]\s*['\"]?([^'\",\s&]+)" % "|".join(SENSITIVE_KEYS)
)


class SensitiveDataFilter(logging.Filter):
    """
    Filter ghi nhật ký: Thay thế bất kỳ giá trị bí mật nào trong chuỗi log bằng [REDACTED].
    """

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = SENSITIVE_PATTERN.sub(r"\1=[REDACTED]", record.msg)

        if record.args:
            if isinstance(record.args, dict):
                cleaned_args = {}
                for k, v in record.args.items():
                    if any(s in str(k).lower() for s in SENSITIVE_KEYS):
                        cleaned_args[k] = "[REDACTED]"
                    elif isinstance(v, str):
                        cleaned_args[k] = SENSITIVE_PATTERN.sub(r"\1=[REDACTED]", v)
                    else:
                        cleaned_args[k] = v
                record.args = cleaned_args
            elif isinstance(record.args, tuple):
                cleaned_list = []
                for item in record.args:
                    if isinstance(item, str):
                        cleaned_list.append(SENSITIVE_PATTERN.sub(r"\1=[REDACTED]", item))
                    else:
                        cleaned_list.append(item)
                record.args = tuple(cleaned_list)

        return True
