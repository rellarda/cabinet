from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    is_student = models.BooleanField(default=False)
    is_tutor = models.BooleanField(default=False)

    def __str__(self):
        if self.is_student:
            return f"{self.username} (Ученик)"
        if self.is_tutor:
            return f"{self.username} (Репетитор)"
        return f"Админ"


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)


class TutorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
