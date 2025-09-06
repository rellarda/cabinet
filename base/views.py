from django.shortcuts import render
from .models import Post
from .forms import PostForm


def home(request):
    posts = Post.objects.all()
    return render(request, "base/home.html", {"posts": posts})

def markdown(request):
    return render(request, "base/markdown.html")

def flex(request):
    return render(request, "base/flex.html")
