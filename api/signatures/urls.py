from django.urls import path

from . import views


urlpatterns = [
    path("api/csrf", views.csrf, name="csrf"),
    path("api/generate", views.generate, name="generate"),
]
