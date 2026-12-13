FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Зависимости отдельным слоем, чтобы не переустанавливать их при правках кода.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# Статика админки собирается на этапе сборки образа.
RUN python manage.py collectstatic --noinput \
    && useradd --create-home app

USER app
EXPOSE 8000
ENTRYPOINT ["sh", "/app/entrypoint.sh"]
