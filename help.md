# Запуск venv
*source venv/bin/activate*
# Выключение venv
*deactivate*
# Запуск сервера 
*python manage.py runserver*
# После добавление новых моделей
*python manage.py makemigrations* (создаем список)
*python manage.py migrate* (кидаем таблицы в базу)
# Создание django project
*python manage.py startproject*
*python manage.py createsuperuser*
# Создание django app
*python manage.py startapp <name>*
добавление в settings.py в список apps <name>
создание в новом app файлик urls.py, после добавление
в конфиг urls.py через include
# Проверка настроек
python manage.py check
# Экспорт зависимостей
uv pip freeze > requirements.txt
# Установка зависимостей
uv pip install -r requirements.txt
