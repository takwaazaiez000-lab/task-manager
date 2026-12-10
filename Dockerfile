FROM python:3.12-slim

WORKDIR /app

ENV TASKS_DB_PATH=/data/tasks.db

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

COPY tasks.db /data/tasks.db

VOLUME ["/data"]

EXPOSE 5000

CMD ["python", "app.py"]