from django.contrib.auth import PermissionDenied
from django.contrib.auth.views import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.db.models import Q

from .forms import ArticleForm
from .models import Article
from course.models import Course


@login_required
def article_detail(request, pk=None):
    article = get_object_or_404(Article, pk=pk)

    return render(request, "material/detail.html", {"article": article})


@login_required
def article_list(request):
    search_query = request.GET.get('search', '')
    
    if request.user.is_tutor:
        articles = Article.objects.filter(author=request.user)
    elif request.user.is_student:
        current_course_id = request.session.get('current_course_id')
        if current_course_id:
            articles = Article.objects.filter(
                included_in_courses__id=current_course_id
            )
        else:
            articles = Article.objects.none()  # Пустой queryset, если курс не выбран
    else:
        articles = Article.objects.none()

    if search_query:
        articles = articles.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query)
        )

    articles = articles.order_by("-created_at")
    return render(request, "material/list.html", {
        "articles": articles,
        "search_query": search_query
    })

@login_required
def article_create(request):
    if request.method == "POST":
        form = ArticleForm(request.POST)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            return redirect("article_list")
    else:
        form = ArticleForm(
            initial={"title": " ", "content": " "}
        )

    return render(request, "material/create.html", {"form": form})



@login_required
def article_edit(request, pk=None):
    article = get_object_or_404(Article, pk=pk)

    if article.author != request.user:
        raise PermissionDenied

    if request.method == "POST":
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            return redirect("article_list")
    else:
        form = ArticleForm(instance=article)

    return render(request, "material/edit.html", {"form": form})


@login_required
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)

    if article.author != request.user:
        raise PermissionDenied

    if request.method == "POST":
        article.delete()
        return redirect("article_list")
    return render(request, "material/delete.html", {"article": article})
