# Docker 部署说明

生产部署以项目根目录的 `docker-compose.yml` 和 `README.md` 为准。

## 边界

- 服务器项目根目录固定为 `/media/qingshan/D/1panel/apps/learning`。
- 前端默认仅监听 `127.0.0.1:8088`，不占用宿主机 80/443。
- 后端只加入项目内部 Docker 网络，不直接暴露宿主端口。
- 正式服务器通过私有 `.env` 使用 PostgreSQL；SQLite 仍可用于单机运行，媒体和 SQLite 备份分别持久化到 `backend/media`、`backups`。
- `.env` 必须提供至少 32 字符的随机 `SECRET_KEY`，不得提交版本库。
- 脚本不会自动停止其他 Compose 项目，也不会修改反向代理、Tailscale、DNS、防火墙或系统服务。

## 本机预检与部署

```bash
cd /media/qingshan/D/1panel/apps/learning
cp .env.docker.example .env
# 设置随机 SECRET_KEY 后：
./deploy.sh deploy
./deploy.sh status
./deploy.sh logs
```

服务器部署前必须先完成只读端口、容器、代理、卷和 Tailscale 审计。任何代理或网络配置变更都需要针对该次具体操作单独确认。
