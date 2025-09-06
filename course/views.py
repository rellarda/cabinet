from django.contrib.auth import PermissionDenied
from .forms import CourseMaterialsForm, StudyPlanForm

from .forms import CourseHomeworksForm
from django.contrib.auth.views import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CourseForm, InviteStudentForm
from .models import Course
from material.models import Article
from homework.models import Homework, HomeworkResult
from django.db.models import Q
from django.contrib import messages
from django.http import HttpResponseForbidden
from user.models import User


@login_required
def course_detail(request, pk=None):
    course = get_object_or_404(Course, pk=pk)
    students = course.students.all()


    if request.user != course.tutor and request.user not in students:
        raise PermissionDenied

    return render(
        request,
        "course/detail.html",
        {
            "course": course,
            "students": students,
        },
    )


@login_required
def course_list(request):
    courses = (
        Course.objects.filter(Q(tutor=request.user) | Q(students=request.user))
        .distinct()
        .order_by("-created_at")
    )
    return render(request, "course/list.html", {"courses": courses})


@login_required
def course_create(request):
    if request.user.is_student:
        return render("home")

    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.tutor = request.user
            course.save()
            return redirect("course_list")
    else:
        form = CourseForm(
            initial={"title": " ", "description": " "}
        )

    return render(request, "course/create.html", {"form": form})


@login_required
def course_edit(request, pk=None):
    course = get_object_or_404(Course, pk=pk)

    if course.tutor != request.user:
        raise PermissionDenied

    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect("course_list")
    else:
        form = CourseForm(instance=course)

    return render(
        request,
        "course/edit.html",
        {
            "form": form,
            "course": course,
        },
    )


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)

    if course.tutor != request.user:
        raise PermissionDenied

    if request.method == "POST":
        course.delete()
        return redirect("course_list")
    return render(request, "course/delete.html", {"course": course})


@login_required
def invite_student(request, pk):
    course = get_object_or_404(Course, id=pk, tutor=request.user)

    if request.method == "POST":
        form = InviteStudentForm(request.POST)
        if form.is_valid():
            student = form.cleaned_data["username"]
            course.students.add(student)
            # неплохо было бы написать, что ученик добавлен
            return redirect("course_edit", pk=pk)
    else:
        form = InviteStudentForm()

    return render(
        request,
        "course/invite.html",
        {
            "form": form,
            "course": course,
        },
    )


@login_required
def students_list(request, pk=None):
    course = get_object_or_404(Course, pk=pk)

    if course.tutor != request.user:
        raise PermissionDenied
    students = course.students.all()
    return render(
        request,
        "course/students_list.html",
        {
            "course": course,
            "students": students,
        },
    )

@login_required
def set_course(request, pk):
    if not request.user.is_student:
        return redirect("home")

    course = get_object_or_404(Course, id=pk)
    request.session["current_course_id"] = int(pk)
    
    # Получаем текущий URL
    current_path = request.GET.get('next', '')
    
    # Если мы находимся на странице учебного плана
    if 'study_plan' in current_path:
        # Перенаправляем на учебный план нового курса
        return redirect('study_plan_detail', pk=pk)
        
    # В остальных случаях возвращаемся на ту же страницу
    redirect_url = request.GET.get('next', 'home')
    return redirect(redirect_url)


@login_required
def edit_articles(request, pk):
    course = get_object_or_404(Course, id=pk, tutor=request.user)
    if request.method == "POST":
        # Передаём request.user как user в форму
        form = CourseMaterialsForm(request.user, request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect("course_detail", pk=pk)
    else:
        # Аналогично передаём request.user
        form = CourseMaterialsForm(request.user, instance=course)
    return render(
        request, "course/edit_articles.html", {"form": form, "course": course}
    )


@login_required
def edit_homeworks(request, pk):
    course = get_object_or_404(Course, id=pk, tutor=request.user)
    if request.method == "POST":
        # Передаём request.user как user в форму
        form = CourseHomeworksForm(request.user, request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect("course_detail", pk=pk)
    else:
        # Аналогично передаём request.user
        form = CourseHomeworksForm(request.user, instance=course)
    return render(
        request, "course/edit_homeworks.html", {"form": form, "course": course}
    )


@login_required
def study_plan_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.user != course.tutor and request.user not in course.students.all():
        raise PermissionDenied
    return render(request, "course/study_plan_detail.html", {"course": course})


@login_required
def study_plan_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if course.tutor != request.user:
        raise PermissionDenied

    if request.method == "POST":
        form = StudyPlanForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect("study_plan_detail", pk=pk)
    else:
        form = StudyPlanForm(instance=course)

    return render(request, "course/study_plan_edit.html", {"form": form, "course": course})

@login_required
def manage_materials(request, pk):
    course = get_object_or_404(Course, pk=pk)
    
    if course.tutor != request.user:
        raise PermissionDenied
    
    # Получаем материалы курса
    course_articles = course.articles.all()
    
    # Получаем все доступные материалы, которые еще не добавлены в курс
    available_articles = Article.objects.exclude(
        id__in=course_articles.values_list('id', flat=True)
    ).filter(author=request.user)
    
    return render(request, 'course/manage_materials.html', {
        'course': course,
        'course_articles': course_articles,
        'available_articles': available_articles,
    })

@login_required
def manage_homeworks(request, pk):
    course = get_object_or_404(Course, pk=pk)
    
    if course.tutor != request.user:
        raise PermissionDenied
    
    # Получаем домашки курса
    course_homeworks = course.homeworks.all()
    
    # Получаем все доступные домашки, которые еще не добавлены в курс
    available_homeworks = Homework.objects.exclude(
        id__in=course_homeworks.values_list('id', flat=True)
    ).filter(tutor=request.user)
    
    return render(request, 'course/manage_homeworks.html', {
        'course': course,
        'course_homeworks': course_homeworks,
        'available_homeworks': available_homeworks,
    })

@login_required
def course_add_article(request, course_id, article_id):
    course = get_object_or_404(Course, pk=course_id)
    article = get_object_or_404(Article, pk=article_id)
    
    if course.tutor != request.user:
        raise PermissionDenied
    
    course.articles.add(article)
    messages.success(request, f'Материал "{article.title}" добавлен в курс')
    
    return redirect('manage_materials', pk=course_id)

@login_required
def course_remove_article(request, course_id, article_id):
    course = get_object_or_404(Course, pk=course_id)
    article = get_object_or_404(Article, pk=article_id)
    
    if course.tutor != request.user:
        raise PermissionDenied
    
    course.articles.remove(article)
    messages.success(request, f'Материал "{article.title}" удален из курса')
    
    return redirect('manage_materials', pk=course_id)

@login_required
def course_add_homework(request, course_id, homework_id):
    course = get_object_or_404(Course, pk=course_id)
    homework = get_object_or_404(Homework, pk=homework_id)
    
    if course.tutor != request.user:
        raise PermissionDenied
    
    course.homeworks.add(homework)
    messages.success(request, f'Домашняя работа "{homework.title}" добавлена в курс')
    
    return redirect('manage_homeworks', pk=course_id)

@login_required
def course_remove_homework(request, course_id, homework_id):
    course = get_object_or_404(Course, pk=course_id)
    homework = get_object_or_404(Homework, pk=homework_id)
    
    if course.tutor != request.user:
        raise PermissionDenied
    
    course.homeworks.remove(homework)
    messages.success(request, f'Домашняя работа "{homework.title}" удалена из курса')
    
    return redirect('manage_homeworks', pk=course_id)


@login_required
def student_profile(request, course_id, student_id):
    course = get_object_or_404(Course, id=course_id)
    student = get_object_or_404(User, id=student_id, is_student=True)
    
    # Проверяем, что пользователь является репетитором этого курса
    if request.user != course.tutor:
        return HttpResponseForbidden("Только для репетитора курса")
    
    # Проверяем, что студент записан на курс
    if not course.students.filter(id=student_id).exists():
        return HttpResponseForbidden("Студент не записан на курс")
    
    return render(request, 'course/student_profile.html', {
        'course': course,
        'student': student,
    })

@login_required
def remove_student(request, course_id, student_id):
    course = get_object_or_404(Course, id=course_id)
    student = get_object_or_404(User, id=student_id, is_student=True)
    
    # Проверяем, что пользователь является репетитором этого курса
    if request.user != course.tutor:
        return HttpResponseForbidden("Только для репетитора курса")
    
    # Проверяем, что студент записан на курс
    if not course.students.filter(id=student_id).exists():
        return HttpResponseForbidden("Студент не записан на курс")
    
    if request.method == "POST":
        course.students.remove(student)
        messages.success(request, f'Студент {student.username} удален из курса')
        return redirect('students_list', pk=course_id)
        
    return render(request, 'course/remove_student.html', {
        'course': course,
        'student': student
    })
