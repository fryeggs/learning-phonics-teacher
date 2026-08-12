FROM node:22-alpine AS frontend-build

ARG VITE_SECURE_APP_URL=""
ARG BUILD_ID=""
ENV VITE_SECURE_APP_URL=$VITE_SECURE_APP_URL
WORKDIR /build/frontend

COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN BUILD_ID="${BUILD_ID:-$(date -u +%Y%m%d%H%M%S)}" && \
    printf '{"buildId":"%s"}\n' "$BUILD_ID" > public/version.json && \
    VITE_APP_BUILD_ID="$BUILD_ID" npm run build

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SERVE_FRONTEND=true \
    FRONTEND_DIST_DIR=/app/frontend_dist
WORKDIR /app

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY --from=frontend-build /build/frontend/dist ./frontend_dist

RUN mkdir -p app/database media logs backups && \
    useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app
USER app

EXPOSE 8088
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8088/ready', timeout=5)" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8088", "--workers", "1"]
