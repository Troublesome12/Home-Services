
from django.contrib import admin
from django.urls import path, include
from users.views import LoginWith2FAView
from .views import HomeView

urlpatterns = [
    path("accounts/login/", LoginWith2FAView.as_view(), name="login"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("admin/", admin.site.urls),
    path("", HomeView.as_view(), name="home"),
    path("", include(("users.urls", "users"), namespace="users")),
    path("", include("profiles.urls")),
    path("", include("catalog.urls")),
    path("", include("bookings.urls")),
]
