# Docker 部署说明

通用生产部署以项目根目录的 `docker-compose.yml` 为准；已审计服务器使用 `docker-compose.server.yml`。

## 边界

- 服务器项目根目录固定为 `/media/qingshan/D/Learning`，项目文件、数据库、媒体和备份均保存在该目录树内。
- 已审计服务器的前端仅监听 `127.0.0.1:8088`，后端仅监听 `127.0.0.1:18089`，不占用宿主机 80/443。
- 服务器 Docker bridge 无法传递容器间流量，因此仅本项目使用 host 网络；两个进程仍只绑定 loopback。
- SQLite、媒体和备份分别持久化到 `backend/app/database`、`backend/media`、`backups`。
- `.env` 必须提供至少 32 字符的随机 `SECRET_KEY`，不得提交版本库。
- 脚本不会自动停止其他 Compose 项目，也不会修改反向代理、Tailscale、DNS、防火墙或系统服务。

## 已审计服务器部署

```bash
cd /media/qingshan/D/Learning
docker compose -f docker-compose.server.yml config
docker compose -f docker-compose.server.yml build
docker compose -f docker-compose.server.yml up -d
docker compose -f docker-compose.server.yml ps
curl -fsS http://127.0.0.1:8088/health
curl -fsS http://127.0.0.1:8088/api/phonics/curriculum
```

这套服务器配置只重建 `learning-backend-1` 和 `learning-frontend-1`，不会修改 Docker daemon、系统 Nginx、Tailscale、DNS、防火墙或其他容器。任何外部域名或 Tailscale 路由变更仍需要针对该次具体操作单独确认。
