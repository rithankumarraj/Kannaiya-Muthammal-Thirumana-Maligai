from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("halls/", views.halls, name="halls"),
    path("gallery/", views.gallery, name="gallery"),
    path("availability/", views.availability, name="availability"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("api/availability/", views.api_public_availability, name="api_public_availability"),
]
