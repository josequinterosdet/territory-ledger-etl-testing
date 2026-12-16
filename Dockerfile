FROM node:24-bookworm-slim AS browser-tests
WORKDIR /lab/bi
COPY bi/package*.json ./
RUN npm ci --no-audit --no-fund

FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends libstdc++6 libatomic1 && rm -rf /var/lib/apt/lists/*
WORKDIR /lab
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
COPY --from=browser-tests /usr/local/bin/node /usr/local/bin/node
RUN node --version
COPY --from=browser-tests /lab/bi/node_modules /lab/bi/node_modules
COPY . .
ENV DBT_SEND_ANONYMOUS_USAGE_STATS=false GX_ANALYTICS_ENABLED=False PYTHONUNBUFFERED=1
CMD ["python", "-m", "scripts.demo"]
