from django.contrib import admin
from django.utils.html import format_html

from .models import ContactInquiry, Event, EventPhoto


class EventPhotoInline(admin.TabularInline):
    model = EventPhoto
    extra = 1
    fields = ("image", "caption", "preview")
    readonly_fields = ("preview",)

    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:56px;width:56px;object-fit:cover;border-radius:8px;" />',
                obj.image.url,
            )
        return "—"

    preview.short_description = "Preview"


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "date", "start_time", "end_time", "color_badge", "photo_count")
    list_filter = ("date", "color")
    search_fields = ("title", "notes")
    inlines = [EventPhotoInline]

    def color_badge(self, obj):
        return format_html(
            '<span style="display:inline-block;width:12px;height:12px;border-radius:50%;background:{};vertical-align:middle;"></span>',
            obj.color,
        )

    color_badge.short_description = "Color"

    def photo_count(self, obj):
        return obj.photos.count()

    photo_count.short_description = "Photos"


@admin.register(EventPhoto)
class EventPhotoAdmin(admin.ModelAdmin):
    list_display = ("event", "caption", "uploaded_at")
    search_fields = ("event__title", "caption")


@admin.register(ContactInquiry)
class ContactInquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "event_date", "created_at")
    list_filter = ("event_date", "created_at")
    search_fields = ("name", "phone", "email", "message")
    readonly_fields = ("created_at",)


admin.site.site_header = "Kannaiya Muthammal Thirumana Maligai — Admin"
admin.site.site_title = "Maligai Admin"
admin.site.index_title = "Administration"
