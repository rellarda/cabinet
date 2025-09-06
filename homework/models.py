from django.db import models
from django.utils import timezone
from datetime import timedelta


class Homework(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    tutor = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        limit_choices_to={"is_tutor": True},
        related_name="tutor_homeworks",
        default=None,
    )
    problems = models.ManyToManyField(
        "problem.Problem",
        default=None,
        related_name='included_in_homeworks',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_draft = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class HomeworkAttempt(models.Model):
    """Модель для хранения каждой попытки решения"""
    homework_result = models.ForeignKey('HomeworkResult', on_delete=models.CASCADE, related_name='attempts')
    attempt_number = models.IntegerField()  # Номер попытки
    submitted_at = models.DateTimeField(auto_now_add=True)
    score = models.FloatField(default=0.0)  # Процент правильных ответов в этой попытке
    solved_problems = models.IntegerField(default=0)  # Количество решенных задач в этой попытке
    completion_time = models.DurationField(null=True, blank=True)  # Время выполнения этой попытки

    class Meta:
        ordering = ['-submitted_at']  # Сортировка по времени отправки (последние первыми)

    def get_completion_time_str(self):
        """Возвращает время выполнения в удобном формате"""
        if not self.completion_time:
            return None
        
        hours = self.completion_time.seconds // 3600
        minutes = (self.completion_time.seconds % 3600) // 60
        
        if hours > 0:
            return f"{hours} ч {minutes} мин"
        return f"{minutes} мин"

    def __str__(self):
        return f"Попытка {self.attempt_number} ({self.score:.1f}%)"


class HomeworkResult(models.Model):
    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name='results')
    student = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        limit_choices_to={"is_student": True},
        related_name="homework_results"
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    total_problems = models.IntegerField(default=0)

    class Meta:
        unique_together = [["homework", "student"]]

    def get_completion_time(self):
        """Возвращает время выполнения в удобном формате"""
        if not self.completed_at:
            return None
        
        delta = self.completed_at - self.started_at
        hours = delta.seconds // 3600
        minutes = (delta.seconds % 3600) // 60
        
        if hours > 0:
            return f"{hours} ч {minutes} мин"
        return f"{minutes} мин"

    def get_latest_attempt(self):
        """Возвращает последнюю попытку"""
        return self.attempts.first()  # first() работает т.к. в Meta ordering = ['-submitted_at']

    def update_stats(self):
        """Обновляет статистику на основе ответов студента"""
        from problem.models import StudentAnswer
        
        # Получаем все задачи в домашке
        problems = self.homework.problems.all()
        self.total_problems = problems.count()
        
        # Получаем все ответы студента на задачи из этой домашки
        student_answers = StudentAnswer.objects.filter(
            student=self.student,
            problem__in=problems
        )
        
        # Считаем правильные ответы для текущей попытки
        correct_answers = student_answers.filter(is_correct=True).count()
        
        # Создаем новую попытку
        attempt = HomeworkAttempt.objects.create(
            homework_result=self,
            attempt_number=self.attempts.count() + 1,
            score=(correct_answers / self.total_problems * 100) if self.total_problems > 0 else 0,
            solved_problems=correct_answers,
            completion_time=timezone.now() - self.started_at if not self.completed_at else None
        )
        
        # Если это первая полная попытка, отмечаем время завершения
        if not self.completed_at and student_answers.count() == self.total_problems:
            self.completed_at = timezone.now()
            self.save()

        return attempt

    def __str__(self):
        latest = self.get_latest_attempt()
        status = "✓" if self.completed_at else "..."
        score = f"{latest.score:.1f}%" if latest else "0%"
        return f"{self.student.username} - {self.homework.title} [{status}] ({score})"


