# Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY ./bot /app
RUN pip install --no-cache-dir python-telegram-bot==20.8
# (если в коде нужны другие библиотеки - добавь requirements.txt и используй pip install -r requirements.txt)
CMD ["python", "mathBot.py"]
