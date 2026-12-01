"""Kiểm tra danh sách ID cho các thao tác dùng chung."""

from rest_framework import serializers


class BulkDeleteSerializer(serializers.Serializer):
    ids = serializers.ListField(child=serializers.CharField(), allow_empty=False, max_length=100)


class SelectedIdsSerializer(serializers.Serializer):
    selected_ids = serializers.ListField(
        child=serializers.CharField(), max_length=100, default=list
    )
