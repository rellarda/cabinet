from django import forms
from .models import Course
from django.contrib.auth import get_user_model
from material.models import Article
from homework.models import Homework

User = get_user_model()


class InviteStudentForm(forms.Form):
    username = forms.CharField(
        label="Имя пользователя",
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": ""}
        ),
    )

    def clean_username(self):
        username = self.cleaned_data["username"]
        try:
            user = User.objects.get(username=username, is_student=True)
        except User.DoesNotExist:
            raise forms.ValidationError("ученик с таким username не найден")
        return user

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "description"]
        widgets = {
            "description": forms.Textarea(
                attrs={
                    "id": "code-editor",
                    "class": "rounded-2 d-none",  # Скрываем оригинальный textarea
                }
            ),
            "title": forms.TextInput(
                attrs={
                    "class": "form-control rounded-2",
                    "style": "width: 300px;",
                }
            ),
        }

class CourseMaterialsForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["articles"]  # Только нужные поля
        widgets = {
            "articles": forms.CheckboxSelectMultiple(attrs={
                'class': 'form-check-input'  # Добавляем классы для стилизации
            })
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["articles"].queryset = Article.objects.filter(author=user)
        self.fields["articles"].label_from_instance = lambda obj: obj.title  # Показываем только заголовки

class CourseHomeworksForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["homeworks"]  # Только нужные поля
        widgets = {
            "homeworks": forms.CheckboxSelectMultiple(attrs={
                'class': 'form-check-input'  # Добавляем классы для стилизации
            })
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["homeworks"].queryset = Homework.objects.filter(tutor=user)
        self.fields["homeworks"].label_from_instance = lambda obj: obj.title  # Показываем только заголовки

class StudyPlanForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["study_plan"]
        widgets = {
            "study_plan": forms.Textarea(
                attrs={
                    "id": "code-editor",
                    "class": "rounded-2 d-none",  # Скрываем оригинальный textarea
                }
            ),
        }
