from django.urls import path 
from . import views


urlpatterns = [
    path("detail/<int:pk>/", views.homework_detail, name="homework_detail"),
    path("delete/<int:pk>/", views.homework_delete, name="homework_delete"),
    path("list/", views.homework_list, name="homework_list"),
    path("edit/<int:pk>/", views.homework_edit, name="homework_edit"),
    path("create/", views.homework_create, name="homework_create"),
    path(
        "homework/<int:homework_id>/submit/",
        views.submit_homework_answers,
        name="submit_homework_answers",
    ),
    path(
        "homework/<int:homework_id>/result/",
        views.homework_result,
        name="homework_result",
    ),
    path(
        "homework/<int:homework_id>/attempts/",
        views.homework_attempts,
        name="homework_attempts",
    ),
    path(
        "homework/<int:homework_id>/attempt/<int:attempt_id>/",
        views.attempt_detail,
        name="attempt_detail",
    ),
    path(
        "homework/<int:pk>/results/",
        views.homework_results,
        name="homework_results",
    ),
    path("add-problem/", views.homework_add_problem, name="homework_add_problem"),
    path("remove-problem/", views.homework_remove_problem, name="homework_remove_problem"),
]
