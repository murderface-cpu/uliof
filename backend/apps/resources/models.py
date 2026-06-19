"""Resource, ResourceCategory, ResourceTag models."""
from django.conf import settings
from django.db import models
from django.utils.text import slugify

from core.models import SoftDeleteModel, TimestampedModel


class ResourceCategory(TimestampedModel):
    name = models.CharField(max_length=120)
    name_sw = models.CharField(max_length=120, blank=True)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=64, blank=True, default="")
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Resource categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class ResourceTag(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Resource(TimestampedModel, SoftDeleteModel):
    LANGUAGES = [("en", "English"), ("sw", "Kiswahili"), ("both", "English + Swahili")]

    title = models.CharField(max_length=240)
    title_sw = models.CharField(max_length=240, blank=True)
    slug = models.SlugField(unique=True, max_length=280)
    summary = models.TextField(blank=True)
    body = models.TextField()  # could be HTML/Tiptap JSON in production
    category = models.ForeignKey(ResourceCategory, on_delete=models.PROTECT, related_name="resources")
    tags = models.ManyToManyField(ResourceTag, blank=True, related_name="resources")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="authored_resources"
    )
    language = models.CharField(max_length=8, choices=LANGUAGES, default="both")
    is_published = models.BooleanField(default=False)
    publish_at = models.DateTimeField(null=True, blank=True)
    featured_image = models.ImageField(upload_to="resources/", null=True, blank=True)
    download_file = models.FileField(upload_to="resources/files/", null=True, blank=True)
    view_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_published", "-created_at"]),
            models.Index(fields=["category", "is_published"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:280]
        super().save(*args, **kwargs)
