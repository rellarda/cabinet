from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("base.urls")),
    path("material/", include("material.urls")),
    path("user/", include("user.urls")),
    path("course/", include("course.urls")),
    path("problem/", include("problem.urls")),
    path("homework/", include("homework.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
