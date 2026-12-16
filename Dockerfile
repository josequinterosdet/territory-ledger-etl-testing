FROM python:3.12-slim
WORKDIR /lab
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
COPY . .
ENV DBT_SEND_ANONYMOUS_USAGE_STATS=false GX_ANALYTICS_ENABLED=False
CMD ["python", "-m", "scripts.release"]
