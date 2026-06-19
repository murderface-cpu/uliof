"""CMS serializers."""
from rest_framework import serializers

from .models import Announcement, Hero, Page


class PageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Page
        fields = ["id", "slug", "title", "title_sw", "body", "body_sw",
                  "is_published", "show_in_footer", "meta_description",
                  "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class HeroSerializer(serializers.ModelSerializer):
    background_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Hero
        fields = ["id", "headline", "headline_sw", "tagline", "tagline_sw",
                  "cta_label", "cta_label_sw", "cta_link", "background_image",
                  "background_image_url", "is_active"]

    def get_background_image_url(self, obj):
        if not obj.background_image:
            return None
        request = self.context.get("request")
        try:
            url = obj.background_image.url
            return request.build_absolute_uri(url) if request else url
        except Exception:
            return None


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = ["id", "kind", "title", "body", "is_active", "starts_at", "ends_at", "created_at"]
        read_only_fields = ["id", "created_at"]
