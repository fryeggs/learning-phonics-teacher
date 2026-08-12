# Docker 部署说明

通用生产部署以项目根目录的 `docker-compose.yml` 为准；已审计服务器使用 `docker-compose.server.yml`。

## 边界

- 服务器项目根目录固定为 `/media/qingshan/D/1panel/apps/learning`。
- 已审计服务器后端仅监听 `127.0.0.1:18089`；前端使用现有 `8088` 入口，由既有 Tailscale Serve 映射到 HTTPS `8443`。
- 服务器 Docker bridge 无法传递容器间流量，因此仅本项目使用 host 网络。
- 正式数据使用 `.env` 中的 PostgreSQL `DATABASE_URL`；SQLite 仍是单机默认，媒体和 SQLite 备份分别持久化到 `backend/media`、`backups`。
- `.env` 必须提供至少 32 字符的随机 `SECRET_KEY`，不得提交版本库。
- 脚本不会自动停止其他 Compose 项目，也不会修改反向代理、Tailscale、DNS、防火墙或系统服务。

## 已审计服务器部署

```bash
cd /media/qingshan/D/1panel/apps/learning
docker compose -f docker-compose.server.yml config
docker compose -f docker-compose.server.yml build
docker compose -f docker-compose.server.yml up -d
docker compose -f docker-compose.server.yml ps
curl -fsS http://127.0.0.1:8088/health
curl -fsS http://127.0.0.1:18089/ready
curl -fsS http://127.0.0.1:8088/api/phonics/curriculum
```

这套服务器配置只重建 `learning-backend-1` 和 `learning-frontend-1`，不会修改 Docker daemon、系统 Nginx、Tailscale、DNS、防火墙或其他容器。任何外部域名或 Tailscale 路由变更仍需要针对该次具体操作单独确认。

## 镜像源不可用时恢复

若 Docker 镜像源暂时无法拉取基础镜像，不要为 Learning 修改全局镜像源或网络配置。先加载已经校验的离线镜像归档，再把指定构建版本切回 Compose 使用的 `latest` 标签：

```bash
cd /media/qingshan/D/1panel/apps/learning
BUILD_ID=<归档文件名中的构建版本>
gzip -dc "backups/learning-images-${BUILD_ID}.tar.gz" | docker load
docker tag "learning-backend:${BUILD_ID}" learning-backend:latest
docker tag "learning-frontend:${BUILD_ID}" learning-frontend:latest
docker compose -f docker-compose.server.yml up -d --no-build
docker compose -f docker-compose.server.yml ps
curl -fsS http://127.0.0.1:18089/ready
```

离线归档必须同时通过 `gzip -t` 和 SHA-256 校验。数据库恢复与镜像恢复是两件事；仅应用镜像回滚时不要覆盖 PostgreSQL。
