FROM python:3.12-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /code

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN adduser -D app
USER app

EXPOSE 8000

CMD ["gunicorn", "app.wsgi", "-b", "0.0.0.0:8000", "-w", "4"]
