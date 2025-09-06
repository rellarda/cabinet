# Платформа для онлайн-обучения

## Обзор проекта

### Описание
Платформа для онлайн-обучения, которая позволяет репетиторам создавать курсы, материалы и домашние задания, а студентам - изучать материалы и выполнять задания. Система автоматически проверяет ответы студентов и ведет статистику их успеваемости.

### Основные возможности
- Создание и управление курсами
- Разработка учебных материалов
- Создание домашних заданий с автоматической проверкой
- Отслеживание прогресса студентов
- Статистика успеваемости с визуализацией данных
- Многократные попытки выполнения заданий

### Технологии
- **Backend:**
  - Django 4.2
  - Python 3.11
  - PostgreSQL
  - Django REST Framework

- **Frontend:**
  - HTML5/CSS3
  - JavaScript (ES6+)
  - GitHub Primer CSS Framework
  - CodeMirror для редакторов кода и Markdown
  - Chart.js для визуализации статистики и графиков

- **Дополнительные инструменты:**
  - Markdown для форматирования текста
  - AJAX для асинхронных запросов
  - Django Forms для валидации данных
  - Django Authentication для авторизации

## Установка и запуск

### Требования
- Python 3.11+
- PostgreSQL 12+
- pip
- virtualenv (опционально, но рекомендуется)

### Пошаговая инструкция

#### 1. Клонирование репозитория
```bash
git clone <URL_вашего_репозитория>
cd platform
```

#### 2. Создание и активация виртуального окружения

**На macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**На Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

#### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

#### 4. Настройка базы данных PostgreSQL

**Создайте базу данных:**
```sql
CREATE DATABASE platform;
CREATE USER your_username WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE platform TO your_username;
```

**Или используйте существующие настройки из settings.py (база: platform, пользователь: rellarda)**

#### 5. Настройка переменных окружения (опционально)

Скопируйте файл `.env.example` в `.env` и отредактируйте под ваши настройки:
```bash
cp .env.example .env
```

Или используйте настройки по умолчанию из `settings.py`.

#### 6. Применение миграций
```bash
python manage.py migrate
```

#### 7. Создание суперпользователя (опционально)
```bash
python manage.py createsuperuser
```

#### 8. Сбор статических файлов (для продакшена)
```bash
python manage.py collectstatic
```

#### 9. Запуск сервера разработки
```bash
python manage.py runserver
```

Приложение будет доступно по адресу: http://localhost:8000

### Дополнительные команды

#### Создание тестовых данных
```bash
python manage.py shell
# Здесь можно создать тестовые объекты
```

#### Запуск тестов
```bash
python manage.py test
```

## Развертывание в продакшене

### Настройки для продакшена

1. **Переменные окружения:**
   - Установите `DEBUG=False`
   - Задайте собственный `SECRET_KEY`
   - Укажите правильные `ALLOWED_HOSTS`

2. **База данных:**
   - Используйте продакшн PostgreSQL сервер
   - Настройте подключение через переменные окружения

3. **Статические файлы:**
   - Настройте веб-сервер (nginx) для раздачи статики
   - Выполните `python manage.py collectstatic`

4. **WSGI сервер:**
   - Используйте gunicorn или uWSGI вместо встроенного сервера
   ```bash
   pip install gunicorn
   gunicorn config.wsgi:application --bind 0.0.0.0:8000
   ```

### Пример конфигурации nginx
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /static/ {
        alias /path/to/your/project/staticfiles/;
    }

    location /media/ {
        alias /path/to/your/project/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Структура проекта
```
platform/
├── base/           # Базовые настройки и утилиты
├── course/         # Управление курсами
├── homework/       # Домашние задания
├── material/       # Учебные материалы
├── problem/        # Задачи и ответы
├── user/           # Пользователи и профили
├── templates/      # HTML шаблоны
├── static/         # Статические файлы
└── media/          # Загружаемые файлы
```

## Модели данных

### Пользователи и профили
#### User (`user/models.py`)
- Базовая модель пользователя, наследуется от `AbstractUser`
- Флаги: `is_student` и `is_tutor`
- Связана с профилями через `OneToOneField`:
  - `StudentProfile` - профиль студента
  - `TutorProfile` - профиль репетитора

### Задачи и ответы
#### Problem (`problem/models.py`)
- Модель задачи
- **Поля:**
  - `title`, `type`, `content`, `answer` - основная информация о задаче
  - `author` - `ForeignKey` к `User` (репетитор, создавший задачу)
  - `attachment` - файл с дополнительными материалами
- **Связи:**
  - `StudentAnswer` - ответы студентов на задачу
  - `Homework` - через `ManyToManyField` (задачи могут быть в разных домашних работах)

#### StudentAnswer (`problem/models.py`)
- Модель ответа студента на задачу
- **Поля:**
  - `student` - `ForeignKey` к `User` (только студенты)
  - `problem` - `ForeignKey` к `Problem`
  - `answer` - текст ответа
  - `is_correct` - правильность ответа
  - `attempt` - `ForeignKey` к `HomeworkAttempt` (к какой попытке относится ответ)
- **Ограничения:**
  - Уникальное ограничение: студент может дать только один ответ на задачу в рамках одной попытки

### Курсы и материалы
#### Course (`course/models.py`)
- Модель курса
- **Поля:**
  - `title`, `description`, `study_plan` - информация о курсе
  - `tutor` - `ForeignKey` к `User` (только репетиторы)
  - `students` - `ManyToManyField` к `User` (только студенты)
  - `articles` - `ManyToManyField` к `Article` (материалы курса)
  - `homeworks` - `ManyToManyField` к `Homework` (домашние работы курса)

#### Article (`material/models.py`)
- Модель учебного материала
- **Поля:**
  - `title`, `content` - содержание материала
  - `author` - `ForeignKey` к `User` (репетитор, создавший материал)
- **Связи:**
  - `Course` - через `ManyToManyField` (материалы могут быть в разных курсах)

### Домашние работы
#### Homework (`homework/models.py`)
- Модель домашней работы
- **Поля:**
  - `title`, `description` - информация о работе
  - `tutor` - `ForeignKey` к `User` (только репетиторы)
  - `problems` - `ManyToManyField` к `Problem` (задачи в работе)
  - `is_draft` - черновик или нет
- **Связи:**
  - `HomeworkResult` - результаты студентов
  - `Course` - через `ManyToManyField` (работа может быть в разных курсах)

#### HomeworkResult (`homework/models.py`)
- Модель результата домашней работы
- **Поля:**
  - `homework` - `ForeignKey` к `Homework`
  - `student` - `ForeignKey` к `User` (только студенты)
  - `started_at`, `completed_at` - время начала и завершения
  - `total_problems` - общее количество задач
- **Связи:**
  - `HomeworkAttempt` - попытки решения
- **Ограничения:**
  - Уникальное ограничение: один студент может иметь только один результат для каждой работы

#### HomeworkAttempt (`homework/models.py`)
- Модель попытки решения домашней работы
- **Поля:**
  - `homework_result` - `ForeignKey` к `HomeworkResult`
  - `attempt_number` - номер попытки
  - `submitted_at` - время отправки
  - `score` - процент правильных ответов
  - `solved_problems` - количество решенных задач
  - `completion_time` - время выполнения
- **Связи:**
  - `StudentAnswer` - ответы в этой попытке
- **Сортировка:**
  - По времени отправки (последние первыми)

## Основные связи и возможности

### Репетитор может:
- Создавать задачи (`Problem`)
- Создавать домашние работы (`Homework`)
- Создавать материалы (`Article`)
- Вести курсы (`Course`)

### Студент может:
- Быть на курсах (`Course`)
- Решать домашние работы (`Homework`)
- Давать ответы на задачи (`StudentAnswer`)
- Иметь результаты по работам (`HomeworkResult`)
- Делать попытки решения (`HomeworkAttempt`)

### Задачи (`Problem`) могут быть:
- В разных домашних работах
- Решены разными студентами
- Созданы разными репетиторами

### Домашние работы (`Homework`) могут быть:
- В разных курсах
- Решены разными студентами
- Содержать разные задачи

### Курсы (`Course`) могут содержать:
- Разных студентов
- Разные домашние работы
- Разные материалы
