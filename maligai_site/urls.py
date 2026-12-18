from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from events import views as event_views

urlpatterns = [
    path("admin/", event_views.admin_dashboard, name="admin_dashboard"),
    path("admin/login/", event_views.admin_login, name="admin_login"),
    path("admin/logout/", event_views.admin_logout, name="admin_logout"),
    path("admin/photos/", event_views.admin_photos, name="admin_photos"),
    path("admin/photos/api/<int:photo_id>/", event_views.api_photo_update, name="admin_photo_update"),
    path("admin/inquiries/", event_views.admin_inquiries, name="admin_inquiries"),
    path("admin/billing/", event_views.admin_billing, name="admin_billing"),
    path("admin/billing/api/save/", event_views.api_billing_save, name="admin_billing_save"),
    path("admin/billing/api/<int:bill_id>/", event_views.api_billing_delete, name="admin_billing_delete"),
    path("admin/calendar/", event_views.admin_calendar, name="admin_calendar"),
    path("admin/calendar/api/events/", event_views.api_events, name="admin_calendar_events"),
    path(
        "admin/calendar/api/events/<int:event_id>/",
        event_views.api_event_detail,
        name="admin_calendar_event_detail",
    ),
    path(
        "admin/calendar/api/events/<int:event_id>/photos/",
        event_views.api_event_photos,
        name="admin_calendar_event_photos",
    ),
    path(
        "admin/calendar/api/photos/<int:photo_id>/",
        event_views.api_photo_delete,
        name="admin_calendar_photo_delete",
    ),
    path(
        "admin/api/inquiries/<int:inquiry_id>/",
        event_views.api_inquiry_delete,
        name="admin_inquiry_delete",
    ),
    path("dj-admin/", admin.site.urls),
    path("", include("events.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
