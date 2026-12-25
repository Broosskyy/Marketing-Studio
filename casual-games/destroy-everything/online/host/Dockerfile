FROM python:3.13-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir --disable-pip-version-check --root-user-action=ignore -r requirements.txt
COPY . ./
USER 10001:10001
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=5s --start-period=30s --retries=3 CMD ["python3","-c","import urllib.request;urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=4)"]
CMD ["python3","server.py","--host","0.0.0.0","--port","8080","--behind-proxy"]
