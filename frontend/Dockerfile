# 多阶段构建 - 构建阶段
FROM node:22-alpine AS build-stage

ARG VITE_SECURE_APP_URL=""
ENV VITE_SECURE_APP_URL=$VITE_SECURE_APP_URL

# 设置工作目录
WORKDIR /app

# 复制package文件
COPY package*.json ./

# 安装依赖
RUN npm ci

# 复制源代码
COPY . .

# 构建应用，并嵌入可轮询的构建版本，防止长期打开的标签页停留在旧课程。
RUN BUILD_ID="$(date -u +%Y%m%d%H%M%S)" && \
    printf '{"buildId":"%s"}\n' "$BUILD_ID" > public/version.json && \
    VITE_APP_BUILD_ID="$BUILD_ID" npm run build

# 生产阶段
FROM nginx:1.27-alpine AS production-stage

# 安装curl用于健康检查
RUN apk add --no-cache curl

# 复制构建结果
COPY --from=build-stage /app/dist /usr/share/nginx/html

# 复制nginx配置
COPY nginx.conf /etc/nginx/nginx.conf

# 创建nginx用户目录
RUN mkdir -p /var/cache/nginx/client_temp && \
    chown -R nginx:nginx /var/cache/nginx && \
    chown -R nginx:nginx /usr/share/nginx/html

# 暴露端口
EXPOSE 8080

# 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -fsS http://localhost:8080/health || exit 1

# 启动nginx
CMD ["nginx", "-g", "daemon off;"]
