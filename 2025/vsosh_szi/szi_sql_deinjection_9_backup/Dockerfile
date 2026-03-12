FROM python:3.9-alpine

# Установка зависимостей
RUN apk add --no-cache \
    sqlite \
    build-base \
    python3-dev \
    libffi-dev \
    openssl-dev

# Установка приложения
WORKDIR /app

# Копирование файлов приложения
COPY main_app.py /app/
COPY templates/ /app/templates/
COPY static/ /app/static/
COPY checkers/ /app/checkers/
COPY task_files/ /app/task_files/

RUN chmod -R ugo+r /app/*
RUN chmod ugo+x /app/task_files/sql_injection
RUN chmod o+w /app/task_files/sql_injection/sql_request.py

# Установка зависимостей Python
RUN pip install --no-cache-dir flask requests

# Создание пользователя с ограниченными правами
RUN adduser -D student
USER student

EXPOSE 5000

# Запуск приложения
CMD ["python", "main_app.py"]
