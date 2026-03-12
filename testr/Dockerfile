FROM debian:latest

RUN apt-get update && \
    apt-get install --no-install-recommends -y \
        python3 python3-pip firefox-esr cron && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY ./.docker/geckodriver /usr/bin/
RUN chmod +x /usr/bin/geckodriver

RUN pip3 install --no-cache-dir --break-system-packages flask 'selenium<4.0.0'

COPY ./ /app
COPY ./.docker/emulate_cron /etc/cron.d/emulate_admin
RUN chmod 0644 /etc/cron.d/emulate_admin && \
    crontab /etc/cron.d/emulate_admin

EXPOSE 5000
ENTRYPOINT ["/bin/bash", "/app/.docker/entrypoint.sh"]
