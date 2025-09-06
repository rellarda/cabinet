from django.db import models
from django.utils import timezone


class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    study_plan = models.TextField(default="", blank=True)  # Поле для учебного плана
    tutor = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        limit_choices_to={"is_tutor": True},
        related_name="tutor_courses",
        default=None,
    )
    students = models.ManyToManyField(
        "user.User",
        limit_choices_to={"is_student": True},
        related_name="student_courses",
        default=None,
    )
    articles = models.ManyToManyField(
        "material.Article",
        default=None,
        related_name='included_in_courses',
    )

    homeworks = models.ManyToManyField(
        "homework.Homework",
        default=None,
        related_name='included_in_courses',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
