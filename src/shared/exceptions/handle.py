import re

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import ErrorDetail, ValidationError
from rest_framework.views import exception_handler

VIETNAMESE_TRANSLATIONS = {
    "This field is required.": "Trường này là bắt buộc.",
    "This field may not be blank.": "Trường này không được để trống.",
    "This field may not be null.": "Trường này không được để trống.",
    "Invalid input.": "Dữ liệu đầu vào không hợp lệ.",
    "A valid integer is required.": "Yêu cầu một số nguyên hợp lệ.",
    "Enter a valid email address.": "Địa chỉ email không hợp lệ.",
    "Must be a valid UUID.": "Giá trị phải là UUID hợp lệ.",
    "Authentication credentials were not provided.": "Vui lòng đăng nhập để tiếp tục.",
    "User is inactive or deleted.": "Tài khoản đã bị khóa hoặc bị vô hiệu hóa.",
    "Token is invalid or expired": "Phiên đăng nhập đã hết hạn hoặc không hợp lệ. Vui lòng đăng nhập lại.",
    "Given token not valid for any token type": "Phiên đăng nhập đã hết hạn hoặc không hợp lệ. Vui lòng đăng nhập lại.",
    "Not found.": "Không tìm thấy dữ liệu.",
    "Invalid page.": "Trang không hợp lệ.",
    "No file was submitted.": "Chưa có tệp nào được gửi lên.",
    "You do not have permission to perform this action.": "Bạn không có quyền thực hiện thao tác này.",
}


def translate_error_message(msg):
    """Dịch các thông báo lỗi mặc định của DRF sang tiếng Việt, giữ nguyên ErrorDetail code."""
    code = getattr(msg, "code", None)
    text = str(msg)
    translated = VIETNAMESE_TRANSLATIONS.get(text)
    if translated is None:
        if "at least" in text and "character" in text:
            match = re.search(r"at least (\d+)", text)
            if match:
                translated = f"Độ dài yêu cầu tối thiểu phải là {match.group(1)} ký tự."
        elif "greater than or equal to" in text:
            match = re.search(r"greater than or equal to (\d+)", text)
            if match:
                translated = f"Giá trị phải lớn hơn hoặc bằng {match.group(1)}."
        elif "less than or equal to" in text:
            match = re.search(r"less than or equal to (\d+)", text)
            if match:
                translated = f"Giá trị phải nhỏ hơn hoặc bằng {match.group(1)}."
    final_text = translated if translated is not None else text
    return ErrorDetail(final_text, code=code) if code else final_text


def translate_error_data(data):
    if isinstance(data, list):
        return [translate_error_data(item) for item in data]
    if isinstance(data, dict):
        return {key: translate_error_data(value) for key, value in data.items()}
    return translate_error_message(data)


def _extract_first_message(details):
    """Lấy thông báo lỗi tiếng Việt cụ thể đầu tiên từ cấu trúc lỗi của DRF."""
    if isinstance(details, str):
        return details
    if isinstance(details, list) and details:
        return _extract_first_message(details[0])
    if isinstance(details, dict):
        if "detail" in details and isinstance(details["detail"], str):
            return details["detail"]
        for value in details.values():
            msg = _extract_first_message(value)
            if msg:
                return msg
    return "Yêu cầu không hợp lệ."


def custom_exception_handler(exc, context):
    """Giữ đầy đủ lỗi theo trường và dịch lỗi DRF phổ biến sang tiếng Việt."""
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(exc.message_dict if hasattr(exc, "message_dict") else exc.messages)
    response = exception_handler(exc, context)
    if response is not None:
        details = translate_error_data(response.data)
        response.data = {
            "detail": _extract_first_message(details),
            "errors": details,
        }
    return response
