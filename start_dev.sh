#!/bin/zsh
set -e

PROJECT_DIR="${0:A:h}"

if [[ ! -x "$PROJECT_DIR/venv/bin/python" ]]; then
  echo "错误：未找到项目 Python 虚拟环境。"
  exit 1
fi

if [[ ! -d "$PROJECT_DIR/frontend/node_modules" ]]; then
  echo "错误：未安装前端依赖。"
  exit 1
fi

cd "$PROJECT_DIR/frontend"
export VITE_EMBED_BACKEND=true
npm run dev -- --host 127.0.0.1 --port 5174 &
SERVER_PID=$!

cleanup() {
  kill "$SERVER_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

for attempt in {1..30}; do
  if ! kill -0 "$SERVER_PID" 2>/dev/null; then
    echo "错误：开发服务启动失败，请查看上方日志。"
    wait "$SERVER_PID"
    exit 1
  fi
  if curl --silent --fail --max-time 1 http://127.0.0.1:5174/health >/dev/null 2>&1; then
    echo "自然拼读英语老师已启动：http://127.0.0.1:5174/"
    echo "前端与 FastAPI 已通过同一端口连接。按 Ctrl+C 停止。"
    wait "$SERVER_PID"
    exit 0
  fi
  sleep 0.3
done

echo "错误：服务在 9 秒内未通过健康检查。"
exit 1
