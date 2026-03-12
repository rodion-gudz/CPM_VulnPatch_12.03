FROM python:3.13-alpine

RUN apk add --no-cache \
    build-base \
    python3-dev \
    libffi-dev \
    openssl-dev \
    mariadb \
    mariadb-client \
    supervisor \
    && pip3 install --no-cache-dir flask requests mysql-connector-python

    # Create a non-root user to run the container
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Set up directories and permissions
RUN mkdir -p /run/mysqld /var/lib/mysql /app /var/log/mysql /var/log/supervisor \
    && chown -R appuser:appgroup /run/mysqld /var/lib/mysql /app /var/log/mysql /var/log/supervisor \
    && chmod 777 /run/mysqld  # Allow non-root to access

# Configure MySQL for the non-root user scenario
RUN mysql_install_db --user=appuser --datadir=/var/lib/mysql

# Set up supervisord to manage processes
COPY --chown=appuser:appgroup supervisord.conf /etc/supervisor/conf.d/supervisord.conf
# RUN chmod 644 /etc/supervisor/conf.d/supervisord.conf

# Copy initialization scripts
COPY --chown=appuser:appgroup my.cnf /etc/mysql/conf.d/
COPY --chown=appuser:appgroup init-db.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/init-db.sh

# Установка приложения
WORKDIR /app

# Копирование файлов приложения
COPY main_app.py /app/
COPY checks.py /app/
COPY db.py /app/
COPY entities.py /app/
COPY templates/ /app/templates/
COPY static/ /app/static/
COPY checkers/ /app/checkers/
COPY task_files/ /app/task_files/

RUN chown -R appuser:appgroup /app
RUN chmod -R ugo+r /app/*
RUN chmod ugo+x /app/task_files/sql_injection
RUN chmod o+w /app/task_files/sql_injection/sql_request.py

EXPOSE 5000

ENV FLAG="vsosh{Pr3P4r3_YOur_5QL_s7AtEMENt5}"

USER appuser

# Start supervisord
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]

