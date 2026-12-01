from django.urls import path

from . import views


urlpatterns = [
    path("api/password-range", views.password_range, name="password-range"),
]
