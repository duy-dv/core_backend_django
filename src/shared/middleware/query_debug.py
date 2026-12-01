import logging
import time

from django.db import connection

logger = logging.getLogger(__name__)


class QueryDebugMiddleware:
    """Middleware hỗ trợ đo số lượng truy vấn SQL và thời gian xử lý khi DEBUG=True."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.time()
        response = self.get_response(request)
        duration = time.time() - start
        logger.debug(
            "SQL DEBUG %s %s: %d queries (%.3fs)",
            request.method,
            request.path,
            len(connection.queries),
            duration,
        )
        return response
