from django.contrib import admin
from .models import Homework 
from .models import HomeworkResult 
from .models import HomeworkAttempt

admin.site.register(Homework)
admin.site.register(HomeworkAttempt)
admin.site.register(HomeworkResult)

