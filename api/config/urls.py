from django.urls import include, path


urlpatterns = [
    path("", include("signatures.urls")),
    path("", include("passwords.urls")),
]
