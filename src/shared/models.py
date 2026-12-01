"""
Các model trừu tượng dùng chung, cung cấp UUID, thông tin tạo/sửa và xóa mềm (soft delete).
"""

import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class AuditAbstractModel(models.Model):
    """Lớp dùng chung cho thông tin tạo/sửa; không tạo bảng riêng trong database."""

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created_by",
        help_text="Người tạo bản ghi",
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_updated_by",
        help_text="Người cập nhật bản ghi",
    )

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class SoftDeleteAbstractModel(models.Model):
    """Mixin trừu tượng dùng chung cho các bảng cần xóa mềm và dọn dẹp sau thời hạn lưu giữ."""

    is_deleted = models.BooleanField(default=False, db_index=True, verbose_name="Đã xóa")
    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
        verbose_name="Thời điểm xóa",
        help_text="Thời điểm đánh dấu xóa để phục vụ việc xóa vĩnh viễn sau khoảng thời gian lưu giữ",
    )

    class Meta:
        abstract = True

    def soft_delete(self, using=None, update_fields=None):
        """Đánh dấu bản ghi đã xóa và ghi nhận thời điểm xóa."""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        if update_fields is not None:
            fields = {"is_deleted", "deleted_at"}
            if hasattr(self, "updated_at"):
                fields.add("updated_at")
            update_fields = set(update_fields) | fields
        self.save(using=using, update_fields=update_fields)

    def restore(self, using=None, update_fields=None):
        """Khôi phục bản ghi đã xóa mềm."""
        self.is_deleted = False
        self.deleted_at = None
        if update_fields is not None:
            fields = {"is_deleted", "deleted_at"}
            if hasattr(self, "updated_at"):
                fields.add("updated_at")
            update_fields = set(update_fields) | fields
        self.save(using=using, update_fields=update_fields)


class UUIDModel(AuditAbstractModel):
    """Kế thừa thông tin tạo/sửa và thêm khóa chính UUID cho model nghiệp vụ."""

    id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, help_text="Định danh duy nhất UUID"
    )

    class Meta:
        abstract = True
