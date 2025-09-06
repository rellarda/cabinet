from django import forms
from .models import Homework
from problem.models import Problem
from django.contrib.auth import get_user_model

User = get_user_model()


class HomeworkForm(forms.ModelForm):
    class Meta:
        model = Homework
        fields = ["title", "description"]
        widgets = {
            "description": forms.Textarea(
                attrs={
                    "id": "code-editor",
                    "class": "rounded-2 d-none",
                }
            ),
            "title": forms.TextInput(
                attrs={
                    "class": "form-control rounded-2",
                    "style": "width: 300px;",
                }
            ),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)

