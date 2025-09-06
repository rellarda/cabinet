from django.db import models


def problem_attachment_path(instance, filename):
    return f"problems/attachments/{filename}"


class Problem(models.Model):
    title = models.TextField(blank=True, null=True)
    type = models.TextField(blank=True, null=True)
    content = models.TextField(blank=True, null=True)
    answer = models.TextField(blank=True, null=True)
    author = models.ForeignKey(
        "user.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="problems",
    )
    attachment = models.FileField(
        upload_to=problem_attachment_path,
        blank=True,
        null=True,
        verbose_name="attachment_file",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class StudentAnswer(models.Model):
    student = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        limit_choices_to={"is_student": True},
        related_name="answers",
    )
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE, related_name="answers")
    answer = models.TextField()
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    attempt = models.ForeignKey(
        "homework.HomeworkAttempt",
        on_delete=models.CASCADE,
        related_name="answers",
        null=True,
        blank=True
    )

    class Meta:
        unique_together = [["student", "problem", "attempt"]]

    def __str__(self):
        return f"{self.student.username} - {self.problem.id}"
