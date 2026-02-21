from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from accounts.views import AuthViewSet, UserViewSet
from tasks.views import TaskViewSet

router = DefaultRouter()
router.register(r"auth/users", UserViewSet, basename="user")
router.register(r"tasks", TaskViewSet, basename="task")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", AuthViewSet.as_view({"post": "register"}), name="auth-register"),
    path("api/auth/login/", AuthViewSet.as_view({"post": "login"}), name="auth-login"),
    path("api/auth/refresh/", AuthViewSet.as_view({"post": "refresh"}), name="auth-refresh"),
    path("api/auth/me/", AuthViewSet.as_view({"get": "me"}), name="auth-me"),
    path("api/", include(router.urls)),
]

