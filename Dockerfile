FROM python:3.12-slim

WORKDIR /app

COPY requirements.worker.txt ./
RUN pip install --no-cache-dir -r requirements.worker.txt

COPY . .

ENV PYTHONUNBUFFERED=1

CMD ["python", "rmq_worker.py"]
