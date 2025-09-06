from django.contrib.auth import PermissionDenied
from django.contrib.auth.views import login_required
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.db.models import Count, Avg, Max, Q
from django.contrib import messages

from .forms import HomeworkForm
from .models import Homework, HomeworkResult, HomeworkAttempt
from course.models import Course
from problem.models import Problem, StudentAnswer


@login_required
def homework_detail(request, pk=None):
    homework = get_object_or_404(Homework, pk=pk)
    problems = Problem.objects.filter(included_in_homeworks__id=pk).order_by("type")
    
    # Если студент, проверяем есть ли уже результат
    result = None
    if request.user.is_student:
        result, created = HomeworkResult.objects.get_or_create(
            homework=homework,
            student=request.user,
        )
        if created:
            result.update_stats()
    
    return render(
        request,
        "homework/detail.html",
        {
            "homework": homework,
            "problems": problems,
            "result": result,
        },
    )


@login_required
def homework_list(request):
    # Инициализируем переменные по умолчанию
    homeworks = Homework.objects.none()
    results_dict = {}
    search_query = request.GET.get('search', '')

    if request.user.is_tutor:
        homeworks = Homework.objects.filter(tutor=request.user)
    elif request.user.is_student:
        current_course_id = request.session.get("current_course_id")
        if current_course_id:
            homeworks = Homework.objects.filter(
                included_in_courses__id=current_course_id
            )
            
            # Получаем результаты для каждой домашки
            results = HomeworkResult.objects.filter(
                homework__in=homeworks,
                student=request.user
            ).select_related('homework')

            # Создаем словарь {homework_id: result}
            results_dict = {}
            for result in results:
                latest_attempt = result.get_latest_attempt()
                if latest_attempt:
                    results_dict[result.homework_id] = {
                        'result': result,
                        'solved': latest_attempt.solved_problems,
                        'total': result.total_problems
                    }

    if search_query:
        homeworks = homeworks.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    homeworks = homeworks.order_by("-created_at")
    return render(request, "homework/list.html", {
        "homeworks": homeworks,
        "results_dict": results_dict,
        "search_query": search_query
    })


@login_required
def homework_create(request):
    if request.user.is_student:
        return redirect("home")

    if request.method == "POST":
        form = HomeworkForm(request.user, request.POST)
        if form.is_valid():
            homework = form.save(commit=False)
            homework.tutor = request.user
            homework.save()
            
            # Добавляем выбранные задачи
            problem_ids = request.POST.get('problem_ids', '').split(',')
            if problem_ids and problem_ids[0]:  # Проверяем, что список не пустой
                problems = Problem.objects.filter(id__in=problem_ids, author=request.user)
                if problems.exists():  # Проверяем, что задачи найдены
                    homework.problems.add(*problems)
            
            form.save_m2m()
            return redirect("homework_detail", pk=homework.id)
    else:
        form = HomeworkForm(request.user, initial={"title": " ", "description": " "})

    # Получаем все задачи пользователя
    available_problems = Problem.objects.filter(author=request.user)
    
    # Получаем уникальные типы задач
    problem_types = available_problems.values_list('type', flat=True).distinct().order_by('type')

    return render(
        request,
        "homework/create.html",
        {
            "form": form,
            "available_problems": available_problems,
            "selected_problems": [],
            "problem_types": problem_types,
        },
    )


@login_required
def homework_edit(request, pk):
    homework = get_object_or_404(Homework, pk=pk)
    if request.user != homework.tutor:
        return redirect("home")

    if request.method == "POST":
        form = HomeworkForm(request.user, request.POST, instance=homework)
        if form.is_valid():
            homework = form.save(commit=False)
            homework.tutor = request.user
            homework.save()
            form.save_m2m()  # Сохраняем связи many-to-many
            return redirect("homework_detail", pk=homework.id)
    else:
        form = HomeworkForm(request.user, instance=homework)

    # Получаем все задачи автора
    available_problems = Problem.objects.filter(author=request.user)
    
    # Получаем уникальные типы задач
    problem_types = available_problems.values_list('type', flat=True).distinct()
    
    # Получаем задачи, которые уже прикреплены к домашке
    selected_problems = homework.problems.all()
    
    # Исключаем выбранные задачи из доступных
    available_problems = available_problems.exclude(id__in=selected_problems)

    return render(request, "homework/edit.html", {
        "form": form,
        "homework": homework,
        "available_problems": available_problems,
        "selected_problems": selected_problems,
        "problem_types": problem_types,
    })


@login_required
def homework_delete(request, pk):
    homework = get_object_or_404(Homework, pk=pk)

    if homework.tutor != request.user:
        raise PermissionDenied

    if request.method == "POST":
        homework.delete()
        return redirect("homework_list")
    return render(request, "homework/delete.html", {"homework": homework})


@login_required
def homework_result(request, homework_id):
    homework = get_object_or_404(Homework, pk=homework_id)
    
    # Для студента показываем его результат
    if request.user.is_student:
        result = get_object_or_404(HomeworkResult, 
            homework=homework,
            student=request.user
        )
        # Получаем последнюю попытку
        latest_attempt = result.get_latest_attempt()
        
        if latest_attempt:
            # Получаем ответы только из последней попытки
            answers = StudentAnswer.objects.filter(
                student=request.user,
                problem__in=homework.problems.all(),
                attempt=latest_attempt
            ).order_by('problem__type')
        else:
            answers = []
        
        return render(request, "homework/result.html", {
            "homework": homework,
            "result": result,
            "answers": answers,
            "attempt": latest_attempt
        })
    
    # Для репетитора показываем результаты всех студентов
    elif request.user == homework.tutor:
        results = HomeworkResult.objects.filter(homework=homework)
        stats = {
            'total_students': results.count(),
            'completed': results.filter(completed_at__isnull=False).count(),
            'avg_score': results.aggregate(Avg('score'))['score__avg'] or 0
        }
        return render(request, "homework/tutor_results.html", {
            "homework": homework,
            "results": results,
            "stats": stats
        })
    
    raise PermissionDenied


@login_required
def homework_attempts(request, homework_id):
    homework = get_object_or_404(Homework, pk=homework_id)
    
    # Получаем результат
    if request.user.is_student:
        result = get_object_or_404(HomeworkResult, 
            homework=homework,
            student=request.user
        )
    elif request.user.is_tutor:
        # Проверяем, является ли репетитор автором домашнего задания
        # или репетитором курса, в котором есть это задание
        is_homework_tutor = homework.tutor == request.user
        is_course_tutor = Course.objects.filter(
            tutor=request.user,
            homeworks=homework
        ).exists()
        
        if not (is_homework_tutor or is_course_tutor):
            raise PermissionDenied
            
        # Получаем результат для конкретного студента, если указан
        student_id = request.GET.get('student_id')
        if student_id:
            result = get_object_or_404(HomeworkResult, 
                homework=homework,
                student_id=student_id
            )
        else:
            raise PermissionDenied
    else:
        raise PermissionDenied
    
    attempts = result.attempts.all()  # Сортировка по времени уже в Meta модели
    
    return render(request, "homework/attempts.html", {
        "homework": homework,
        "result": result,
        "attempts": attempts
    })


@login_required
def submit_homework_answers(request, homework_id):
    if not request.user.is_student:
        return redirect("home")

    homework = get_object_or_404(Homework, pk=homework_id)
    problems = homework.problems.all()

    # Получаем или создаем запись о результате
    result, created = HomeworkResult.objects.get_or_create(
        homework=homework,
        student=request.user,
    )

    if request.method == "POST":
        # Создаем новую попытку
        attempt = HomeworkAttempt.objects.create(
            homework_result=result,
            attempt_number=result.attempts.count() + 1
        )
        
        # Сохраняем ответы
        correct_answers = 0
        total_answers = 0
        
        for problem in problems:
            answer_key = f"answer_{problem.id}"
            if answer_key in request.POST:
                answer_text = request.POST[answer_key].strip()
                if answer_text:  # Сохраняем только непустые ответы
                    # Автоматическая проверка
                    is_correct = (answer_text.lower() == problem.answer.lower()) if problem.answer else False
                    
                    # Создаем новый ответ для этой попытки
                    StudentAnswer.objects.create(
                        student=request.user,
                        problem=problem,
                        answer=answer_text,
                        is_correct=is_correct,
                        attempt=attempt
                    )
                    
                    if is_correct:
                        correct_answers += 1
                    total_answers += 1
        
        # Обновляем статистику попытки
        attempt.score = (correct_answers / len(problems) * 100) if problems else 0
        attempt.solved_problems = correct_answers
        attempt.completion_time = timezone.now() - result.started_at if not result.completed_at else None
        attempt.save()
        
        # Если это первая полная попытка, отмечаем время завершения
        if not result.completed_at and total_answers == len(problems):
            result.completed_at = timezone.now()
            result.total_problems = len(problems)
            result.save()
        
        return redirect('homework_result', homework_id=homework_id)

    return redirect("homework_list")


@login_required
def attempt_detail(request, homework_id, attempt_id):
    homework = get_object_or_404(Homework, pk=homework_id)
    
    # Получаем попытку и связанный с ней результат
    attempt = get_object_or_404(HomeworkAttempt, id=attempt_id)
    result = attempt.homework_result
    
    # Проверяем права доступа
    if request.user.is_student:
        # Студент может смотреть только свои попытки
        if result.student != request.user:
            raise PermissionDenied
    elif request.user.is_tutor:
        # Репетитор может смотреть попытки только в своих домашних работах
        if homework.tutor != request.user:
            raise PermissionDenied
    else:
        raise PermissionDenied
    
    # Получаем задачи из текущей домашней работы
    homework_problems = homework.problems.all()
    
    # Получаем ответы только для этой конкретной попытки и только по задачам из текущей домашней работы
    answers = StudentAnswer.objects.filter(
        student=result.student,
        problem__in=homework_problems,  # Только задачи из текущей домашней работы
        attempt=attempt  # Только ответы из текущей попытки
    ).order_by('problem__type')
    
    return render(request, "homework/attempt_detail.html", {
        "homework": homework,
        "result": result,
        "attempt": attempt,
        "answers": answers
    })


@login_required
def homework_results(request, pk):
    homework = get_object_or_404(Homework, pk=pk)
    
    if request.user != homework.tutor:
        raise PermissionDenied
    
    # Получаем все результаты для этой домашки
    results = HomeworkResult.objects.filter(homework=homework)
    
    # Считаем статистику
    total_students = results.count()
    completed_count = results.filter(completed_at__isnull=False).count()
    
    # Средний балл по последним попыткам
    avg_score = 0
    if total_students > 0:
        total_score = 0
        for result in results:
            latest = result.get_latest_attempt()
            if latest:
                total_score += latest.score
        avg_score = total_score / total_students
    
    # Среднее количество попыток
    avg_attempts = results.annotate(attempts_count=Count('attempts')).aggregate(
        avg=Avg('attempts_count')
    )['avg'] or 0
    
    return render(request, "homework/results.html", {
        "homework": homework,
        "results": results,
        "total_students": total_students,
        "completed_count": completed_count,
        "avg_score": avg_score,
        "avg_attempts": avg_attempts,
    })


@login_required
def homework_add_problem(request):
    if request.method == "POST":
        problem_id = request.POST.get('problem_id')
        homework_id = request.POST.get('homework_id')
        problem = get_object_or_404(Problem, id=problem_id, author=request.user)
        homework = get_object_or_404(Homework, id=homework_id, tutor=request.user)
        homework.problems.add(problem)
        return JsonResponse({'success': True})
    return JsonResponse({'success': False})


@login_required
def homework_remove_problem(request):
    if request.method == "POST":
        problem_id = request.POST.get('problem_id')
        homework_id = request.POST.get('homework_id')
        problem = get_object_or_404(Problem, id=problem_id, author=request.user)
        homework = get_object_or_404(Homework, id=homework_id, tutor=request.user)
        homework.problems.remove(problem)
        return JsonResponse({'success': True})
    return JsonResponse({'success': False})
