FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev linux-libc-dev \
    && pip install --no-cache-dir -r requirements.txt \
    && rm -rf /var/lib/apt/lists/*

ARG UID=10001
RUN useradd --create-home --uid "$UID" appuser
USER appuser
COPY *.py ./
CMD ["python", "main.py", "--bez-sucelja"]
