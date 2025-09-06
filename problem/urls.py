from django.urls import path
from . import views


urlpatterns = [
    path("problem/<int:pk>/", views.problem_detail, name="problem_detail"),
    path("problem/list/", views.problem_list, name="problem_list"),
    path("problem/create/", views.problem_create, name="problem_create"),
    path("problem/<int:pk>/edit/", views.problem_edit, name="problem_edit"),
    path("problem/<int:pk>/delete/", views.problem_delete, name="problem_delete"),
    path("stat/", views.statistics_view, name="stat"),
    path("student/<int:student_id>/course/<int:course_id>/stats/", 
         views.student_statistics_view, 
         name="student_stats"),
]
