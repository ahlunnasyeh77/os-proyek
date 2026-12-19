FROM python:3.12-slim
WORKDIR /app
COPY sibuk.py .
CMD ["python3", "-u", "sibuk.py"]
