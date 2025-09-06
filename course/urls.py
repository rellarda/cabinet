from django.urls import path
from . import views


urlpatterns = [
    path("detail/<int:pk>/", views.course_detail, name="course_detail"),
    path("delete/<int:pk>/", views.course_delete, name="course_delete"),
    path("list/", views.course_list, name="course_list"),
    path("edit/<int:pk>/", views.course_edit, name="course_edit"),
    path("create/", views.course_create, name="course_create"),
    path("invite_student/<int:pk>/", views.invite_student, name="invite_student"),
    path("set/<int:pk>/", views.set_course, name="set_course"),
    path("students_list/<int:pk>/", views.students_list, name="students_list"),
    path("invite/<int:pk>/", views.invite_student, name="invite_student"),
    path("students/<int:pk>/", views.students_list, name="students_list"),
    path("study_plan/<int:pk>/", views.study_plan_detail, name="study_plan_detail"),
    path("study_plan/<int:pk>/edit/", views.study_plan_edit, name="study_plan_edit"),
    
    # Управление материалами
    path("<int:pk>/materials/", views.manage_materials, name="manage_materials"),
    path("<int:course_id>/add-article/<int:article_id>/", views.course_add_article, name="course_add_article"),
    path("<int:course_id>/remove-article/<int:article_id>/", views.course_remove_article, name="course_remove_article"),
    
    # Управление домашними работами
    path("<int:pk>/homeworks/", views.manage_homeworks, name="manage_homeworks"),
    path("<int:course_id>/add-homework/<int:homework_id>/", views.course_add_homework, name="course_add_homework"),
    path("<int:course_id>/remove-homework/<int:homework_id>/", views.course_remove_homework, name="course_remove_homework"),
    
    # Профиль студента
    path("<int:course_id>/student/<int:student_id>/", views.student_profile, name="student_profile"),
    path("<int:course_id>/student/<int:student_id>/remove/", views.remove_student, name="remove_student"),
]
