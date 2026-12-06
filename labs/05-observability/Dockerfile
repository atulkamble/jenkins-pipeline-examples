FROM python:3.13-alpine
WORKDIR /app
COPY app.py smoke.py ./
USER 65534:65534
EXPOSE 8080
CMD ["python", "-u", "app.py"]
