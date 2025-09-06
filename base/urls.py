from django.urls import path
from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("markdown", views.markdown, name="markdown"),
    path("flex", views.flex, name="flex"),
]

