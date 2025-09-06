from django.contrib.auth import PermissionDenied
from django.contrib.auth.views import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ProblemForm
from .models import Problem
from .models import StudentAnswer
from course.models import Course
from django.contrib.auth import get_user_model
from django.db.models import Sum, Count, Case, When, F, FloatField, ExpressionWrapper, Min, Q
import json

User = get_user_model()


@login_required
def problem_detail(request, pk=None):
    problem = get_object_or_404(Problem, pk=pk)

    return render(request, "problem/detail.html", {"problem": problem})


@login_required
def problem_list(request):
    search_query = request.GET.get('search', '')
    
    if request.user.is_tutor:
        problems = Problem.objects.filter(author=request.user)
    elif request.user.is_student:
        current_course_id = request.session.get("current_course_id")
        if current_course_id:
            problems = Problem.objects.filter(
                included_in_courses__id=current_course_id
            )
        else:
            problems = Problem.objects.none()  # Пустой queryset, если курс не выбран
    else:
        problems = Problem.objects.none()

    if search_query:
        problems = problems.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query)
            | Q(type__icontains=search_query)
        )

    problems = problems.order_by("-created_at")
    return render(request, "problem/list.html", {
        "problems": problems,
        "search_query": search_query
    })


@login_required
def problem_create(request):
    if request.method == "POST":
        form = ProblemForm(request.POST, request.FILES)
        if form.is_valid():
            problem = form.save(commit=False)
            problem.author = request.user
            problem.save()
            return redirect("problem_list")
    else:
        form = ProblemForm(
            initial={
                "title": "",
                "content": "",
            }
        )

    return render(request, "problem/create.html", {"form": form})


@login_required
def problem_edit(request, pk=None):
    problem = get_object_or_404(Problem, pk=pk)

    if problem.author != request.user:
        raise PermissionDenied
    if request.method == "POST":
        form = ProblemForm(
            request.POST, request.FILES, instance=problem
        )  # request.FILES!
        if form.is_valid():
            form.save()
            return redirect("problem_detail", pk=problem.id)
    else:
        form = ProblemForm(instance=problem)
    return render(request, "problem/edit.html", {"form": form})


@login_required
def problem_delete(request, pk):
    problem = get_object_or_404(Problem, pk=pk)

    if problem.author != request.user:
        raise PermissionDenied

    if request.method == "POST":
        problem.delete()
        return redirect("problem_list")
    return render(request, "problem/delete.html", {"problem": problem})


@login_required
def statistics_view(request):
    if not request.user.is_student:
        return HttpResponseForbidden()

    current_course_id = request.session.get("current_course_id")
    if not current_course_id:
        return render(request, "problem/stats.html", {"stats": [], "has_course": False})

    # Получаем первые попытки для каждой задачи
    first_attempts = (
        StudentAnswer.objects.filter(
            student=request.user,
            problem__included_in_homeworks__included_in_courses__id=current_course_id
        )
        .values('problem')
        .annotate(first_attempt=Min('created_at'))
        .values('problem', 'first_attempt')
    )

    # Получаем статистику по первым попыткам
    stats = (
        StudentAnswer.objects.filter(
            student=request.user,
            problem__included_in_homeworks__included_in_courses__id=current_course_id,
            created_at__in=first_attempts.values('first_attempt')
        )
        .values("problem__type")
        .annotate(
            total=Count("id"),
            correct=Sum(Case(When(is_correct=True, then=1), default=0)),
            success_rate=ExpressionWrapper(
                100.0 * F("correct") / F("total"), output_field=FloatField()
            ),
        )
    )

    # Конвертируем в список для сортировки
    stats_list = list(stats)
    # Сортируем по числовому значению типа
    stats_list.sort(key=lambda x: int(x['problem__type']))

    # Подготавливаем данные для графика
    chart_data = {
        'labels': [str(stat['problem__type']) for stat in stats_list],
        'success_rates': [float(stat['success_rate']) for stat in stats_list],
        'total_problems': [int(stat['total']) for stat in stats_list],
        'solved_problems': [int(stat['correct']) for stat in stats_list],
    }

    return render(request, "problem/stats.html", {
        "stats": stats_list,
        "chart_data": json.dumps(chart_data),
        "has_course": True
    })


@login_required
def student_statistics_view(request, student_id, course_id):
    if not request.user.is_tutor:
        return HttpResponseForbidden()

    # Проверяем, что репетитор имеет доступ к этому курсу
    course = get_object_or_404(Course, pk=course_id, tutor=request.user)
    student = get_object_or_404(User, pk=student_id, is_student=True)

    # Получаем первые попытки для каждой задачи
    first_attempts = (
        StudentAnswer.objects.filter(
            student=student,
            problem__included_in_homeworks__included_in_courses=course
        )
        .values('problem')
        .annotate(first_attempt=Min('created_at'))
        .values('problem', 'first_attempt')
    )

    # Получаем статистику по первым попыткам
    stats = (
        StudentAnswer.objects.filter(
            student=student,
            problem__included_in_homeworks__included_in_courses=course,
            created_at__in=first_attempts.values('first_attempt')
        )
        .values("problem__type")
        .annotate(
            total=Count("id"),
            correct=Sum(Case(When(is_correct=True, then=1), default=0)),
            success_rate=ExpressionWrapper(
                100.0 * F("correct") / F("total"), output_field=FloatField()
            ),
        )
    )

    # Конвертируем в список для сортировки
    stats_list = list(stats)
    # Сортируем по числовому значению типа
    stats_list.sort(key=lambda x: int(x['problem__type']))

    # Подготавливаем данные для графика
    chart_data = {
        'labels': [str(stat['problem__type']) for stat in stats_list],
        'success_rates': [float(stat['success_rate']) for stat in stats_list],
        'total_problems': [int(stat['total']) for stat in stats_list],
        'solved_problems': [int(stat['correct']) for stat in stats_list],
    }

    return render(request, "problem/stats.html", {
        "stats": stats_list,
        "chart_data": json.dumps(chart_data),
        "has_course": True,
        "student": student,
        "course": course,
        "viewing_other_student": True
    })
