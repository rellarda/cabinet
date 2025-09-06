from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [
    path("register/", views.user_register, name="user_register"),
    path("login/", views.user_login, name="user_login"),
    path("logout/", views.user_logout, name="user_logout"),
    path("student_dashboard/", views.student_dashboard, name="student_dashboard"),
    path("tutor_dashboard/", views.tutor_dashboard, name="tutor_dashboard"),
    path("settings/", views.user_settings, name="user_settings"),
    path("password_change/", views.password_change, name="password_change"),
]
