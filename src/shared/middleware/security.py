"""
Middleware bổ sung tiêu đề bảo mật HTTP (Security Headers) bao gồm CSP,
chống MIME sniffing và chống clickjacking.
"""


class SecurityHeadersMiddleware:
    """Tự động gắn các HTTP response headers bảo mật tiêu chuẩn cho toàn bộ request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        csp_directives = [
            "default-src 'self'",
            "img-src 'self' data: https: blob:",
            "frame-ancestors 'self'",
        ]
        response["Content-Security-Policy"] = "; ".join(csp_directives)
        response["X-Content-Type-Options"] = "nosniff"
        response["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"

        return response
