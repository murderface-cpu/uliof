"""Resource serializers."""
from rest_framework import serializers

from .models import Resource, ResourceCategory, ResourceTag


class ResourceTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResourceTag
        fields = ["id", "name", "slug"]


class ResourceCategorySerializer(serializers.ModelSerializer):
    resource_count = serializers.IntegerField(source="resources.count", read_only=True)

    class Meta:
        model = ResourceCategory
        fields = ["id", "name", "name_sw", "slug", "icon", "description", "order", "resource_count"]


class ResourceSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_slug = serializers.CharField(source="category.slug", read_only=True)
    author_email = serializers.CharField(source="author.email", read_only=True, default=None)
    tags = ResourceTagSerializer(many=True, read_only=True)
    download_url = serializers.SerializerMethodField()
    featured_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Resource
        fields = [
            "id", "title", "title_sw", "slug", "summary", "body",
            "category", "category_name", "category_slug", "tags",
            "author", "author_email", "language", "is_published", "publish_at",
            "featured_image", "featured_image_url", "download_file", "download_url",
            "view_count", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "slug", "view_count", "author_email", "category_name", "category_slug",
            "download_url", "featured_image_url", "created_at", "updated_at",
        ]

    def get_download_url(self, obj):
        if not obj.download_file:
            return None
        request = self.context.get("request")
        try:
            url = obj.download_file.url
            return request.build_absolute_uri(url) if request else url
        except Exception:
            return None

    def get_featured_image_url(self, obj):
        if not obj.featured_image:
            return None
        request = self.context.get("request")
        try:
            url = obj.featured_image.url
            return request.build_absolute_uri(url) if request else url
        except Exception:
            return None
