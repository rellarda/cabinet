from django.contrib.auth.views import login_required
from .models import Course

def current_course(request):
    if not request.user.is_authenticated:
        return {'current_course': None}

    # Если пользователь - студент
    if request.user.is_student:
        # Пытаемся получить курс из сессии
        if 'current_course_id' in request.session:
            try:
                course = Course.objects.get(
                    id=request.session['current_course_id'],
                    students=request.user  # Проверяем, что студент в курсе
                )
                return {'current_course': course}
            except Course.DoesNotExist:
                # Если курс не найден или студент не в курсе - удаляем из сессии
                request.session.pop('current_course_id', None)

        # Если нет курса в сессии - берем первый курс студента
        course = request.user.student_courses.first()
        if course:
            # Сохраняем ID курса в сессии
            request.session['current_course_id'] = course.id
            return {'current_course': course}

    return {'current_course': None}
