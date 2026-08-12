#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

fail() {
  printf '错误：%s\n' "$1" >&2
  exit 1
}

command -v docker >/dev/null 2>&1 || fail "未找到 Docker"
docker compose version >/dev/null 2>&1 || fail "当前 Docker 不支持 Compose"
[[ -f .env ]] || fail "缺少 .env；请从 .env.docker.example 创建并设置 SECRET_KEY"

secret="$(sed -n 's/^SECRET_KEY=//p' .env | tail -n 1)"
[[ ${#secret} -ge 32 ]] || fail "SECRET_KEY 必须至少 32 个字符"
unset secret

app_port="$(sed -n 's/^APP_PORT=//p' .env | tail -n 1)"
app_port="${app_port:-8088}"
[[ "$app_port" =~ ^[0-9]+$ ]] || fail "APP_PORT 必须是数字"

mkdir -p backend/app/database backend/media backups
docker compose config >/dev/null

case "${1:-deploy}" in
  deploy)
    docker compose build
    docker compose up -d --remove-orphans
    docker compose ps
    for _ in {1..30}; do
      if curl -fsS "http://127.0.0.1:${app_port}/ready" >/dev/null; then
        printf '部署完成：http://127.0.0.1:%s\n' "$app_port"
        exit 0
      fi
      sleep 2
    done
    docker compose ps
    fail "容器已启动，但健康检查未在 60 秒内通过"
    ;;
  status)
    docker compose ps
    ;;
  logs)
    docker compose logs --tail=200
    ;;
  *)
    fail "仅支持 deploy、status、logs"
    ;;
esac
