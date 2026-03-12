FROM python:3.13-alpine

RUN apk add --no-cache \
    build-base \
    python3-dev \
    libffi-dev \
    openssl-dev \
    && pip3 install --no-cache-dir flask requests

    # Create a non-root user to run the container
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Установка приложения
WORKDIR /app

# Копирование файлов приложения
COPY main_app.py /app/
COPY checks.py /app/
COPY templates/ /app/templates/
COPY static/ /app/static/
COPY checkers/ /app/checkers/
COPY task_files/ /app/task_files/

RUN chown -R appuser:appgroup /app
RUN chmod -R ugo+r /app/*
RUN chmod ugo+x /app/task_files/ssti_injection
RUN chmod o+w /app/task_files/ssti_injection/ssti_request.py

EXPOSE 5000

ENV FLAG="vsosh{seVen_TimEs_SevEN_1s_foUrtY_nIne}"

USER appuser

# Start supervisord
CMD ["python3", "main_app.py"]

