from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from .forms import UserRegistrationForm, UserLoginForm, UserSettingsForm, UserPasswordChangeForm


def user_register(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)

            if user.is_student:
                return redirect("student_dashboard")
            elif user.is_tutor:
                return redirect("course_list")
    else:
        form = UserRegistrationForm()

    return render(request, "user/register.html", {"form": form})


def user_login(request):
    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            if user.is_student:
                return redirect("student_dashboard")
            elif user.is_tutor:
                return redirect("course_list")
    else:
        form = UserLoginForm(request)

    return render(request, "user/login.html", {"form": form})


def user_logout(request):
    logout(request)
    return redirect("home")


@login_required
def student_dashboard(request):
    if not request.user.is_student:
        return HttpResponseForbidden("Только для студентов")
    return render(request, "user/student_dashboard.html")


@login_required
def tutor_dashboard(request):
    if not request.user.is_tutor:
        return HttpResponseForbidden("Только для репетиторов")
    return render(request, "user/tutor_dashboard.html")


@login_required
def user_settings(request):
    if request.method == 'POST':
        form = UserSettingsForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Настройки успешно сохранены')
            return redirect('user_settings')
    else:
        form = UserSettingsForm(instance=request.user)
    
    return render(request, 'user/settings.html', {'form': form})


@login_required
def password_change(request):
    if request.method == 'POST':
        form = UserPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Обновляем сессию, чтобы пользователь не вылетел
            messages.success(request, 'Пароль успешно изменен')
            return redirect('user_settings')
    else:
        form = UserPasswordChangeForm(request.user)
    
    return render(request, 'user/password_change.html', {'form': form})
