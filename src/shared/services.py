"""Nghiệp vụ dùng chung cho nhiều module."""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from shared.models import AuditAbstractModel, SoftDeleteAbstractModel


@transaction.atomic
def delete_many(queryset, ids, *, check_permission):
    """Chỉ xóa khi mọi ID đều tồn tại trong phạm vi quyền và được phép xóa."""
    if not ids or len(ids) > 100:
        raise ValidationError({"ids": "Cần từ 1 đến 100 ID."})

    pk_field = queryset.model._meta.pk
    coerced_ids = set()
    for val in ids:
        try:
            coerced_ids.add(pk_field.to_python(val))
        except Exception as exc:
            raise ValidationError({"ids": f"Giá trị ID không hợp lệ: {val}"}) from exc

    if not coerced_ids or len(coerced_ids) > 100:
        raise ValidationError({"ids": "Cần từ 1 đến 100 ID."})

    # Giữ phạm vi quyền của queryset; khóa hàng trên bảng gốc để tránh lỗi GROUP BY khi có annotate.
    scoped_ids = list(queryset.filter(pk__in=coerced_ids).values_list("pk", flat=True))
    if len(scoped_ids) != len(coerced_ids):
        raise ValidationError({"ids": "Có bản ghi không tồn tại hoặc không được phép truy cập."})

    objects = list(queryset.model.objects.select_for_update().filter(pk__in=scoped_ids))
    for obj in objects:
        check_permission(obj)

    # Kiểm tra hết trước khi xóa. Nếu model hỗ trợ xóa mềm thì đánh dấu is_deleted và deleted_at.
    target_qs = queryset.model.objects.filter(pk__in=scoped_ids)
    if issubclass(queryset.model, SoftDeleteAbstractModel):
        now = timezone.now()
        update_kwargs = {"is_deleted": True, "deleted_at": now}
        if issubclass(queryset.model, AuditAbstractModel):
            update_kwargs["updated_at"] = now
        target_qs.update(**update_kwargs)
    else:
        target_qs.delete()
