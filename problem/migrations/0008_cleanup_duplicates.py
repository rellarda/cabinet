from django.db import migrations

def cleanup_duplicates(apps, schema_editor):
    StudentAnswer = apps.get_model('problem', 'StudentAnswer')
    
    # Получаем все ответы
    answers = StudentAnswer.objects.all()
    
    # Для каждого ответа оставляем только последний
    seen = set()  # (student_id, problem_id)
    to_delete = []
    
    for answer in answers.order_by('created_at'):  # Сортируем по времени создания
        key = (answer.student_id, answer.problem_id)
        if key in seen:
            to_delete.append(answer.id)
        else:
            seen.add(key)
    
    # Удаляем дубликаты
    if to_delete:
        StudentAnswer.objects.filter(id__in=to_delete).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('problem', '0007_alter_studentanswer_unique_together_and_more'),
    ]

    operations = [
        migrations.RunPython(cleanup_duplicates, migrations.RunPython.noop),
    ] 