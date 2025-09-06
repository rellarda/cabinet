from django import forms
from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "content"]
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "id": "code-editor",
                    "class": "rounded-2 d-none",
                }
            ),
            "title": forms.TextInput(
                attrs={
                    "class": "form-control text-center rounded-2",
                    "style": "width: 300px;",
                }
            ),
        }
