from django import forms
from .models import Problem


class ProblemForm(forms.ModelForm):
    class Meta:
        model = Problem
        fields = ["title", "type", "content", "answer", "attachment"]
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "id": "code-editor",
                    "class": "rounded-2 d-none",  # Скрываем оригинальный textarea
                }
            ),
            "title": forms.TextInput(
                attrs={
                    "class": "form-control text-center rounded-2",
                    "style": "width: 300px;",
                }
            ),
            "type": forms.TextInput(
                attrs={
                    "class": "form-control text-center rounded-2",
                    "style": "width: 300px;",
                }
            ),
            "answer": forms.TextInput(
                attrs={
                    "class": "form-control text-center rounded-2",
                    "style": "width: 300px;",
                }
            ),
            "attachment": forms.ClearableFileInput(  # Добавили виджет для файла
                attrs={
                    "class": "form-control text-center rounded-2",
                    "style": "width: 300px;",
                    "accept": ".pdf,.doc,.docx,.txt,.zip"  # Ограничение типов файлов (опционально)
                }
            ),
        }
