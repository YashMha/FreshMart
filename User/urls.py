from django.urls import path
from django.contrib.auth import views as auth_views
from .views import register, profile, logout_view

app_name = "user"

urlpatterns = [
    path("register/", register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="user/login.html", redirect_authenticated_user=True), name="login"),
    path("logout/", logout_view, name="logout"),
    path("profile/", profile, name="profile"),
]
