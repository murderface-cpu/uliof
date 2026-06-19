"""CMS models: Page, Hero, Announcement."""
from django.db import models
from django.utils.text import slugify

from core.models import SoftDeleteModel, TimestampedModel


class Page(TimestampedModel, SoftDeleteModel):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=200)
    title_sw = models.CharField(max_length=200, blank=True)
    body = models.TextField()
    body_sw = models.TextField(blank=True)
    is_published = models.BooleanField(default=True)
    show_in_footer = models.BooleanField(default=False)
    meta_description = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class Hero(TimestampedModel):
    headline = models.CharField(max_length=200)
    headline_sw = models.CharField(max_length=200, blank=True)
    tagline = models.CharField(max_length=300, blank=True)
    tagline_sw = models.CharField(max_length=300, blank=True)
    cta_label = models.CharField(max_length=80, default="Get Help")
    cta_label_sw = models.CharField(max_length=80, blank=True, default="Pata Msaada")
    cta_link = models.CharField(max_length=200, default="/get-help")
    background_image = models.ImageField(upload_to="cms/hero/", null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Hero sections"
        ordering = ["-is_active", "-created_at"]

    def __str__(self):
        return self.headline


class Announcement(TimestampedModel):
    KIND = [("info", "Info"), ("warning", "Warning"), ("success", "Success"), ("danger", "Danger")]

    kind = models.CharField(max_length=10, choices=KIND, default="info")
    title = models.CharField(max_length=160)
    body = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
