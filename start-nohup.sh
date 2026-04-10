#!/usr/bin/env sh

set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$SCRIPT_DIR"

APP_MODULE="${APP_MODULE:-app.main:app}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8100}"
CONDA_ENV_NAME="${1:-navi_app}"
LOG_DIR="$SCRIPT_DIR/logs"
RUN_DIR="$SCRIPT_DIR/run"
PID_FILE="$RUN_DIR/ai-gateway.pid"
LOG_FILE="$LOG_DIR/ai-gateway-$(date +%Y%m%d-%H%M%S).log"

mkdir -p "$LOG_DIR" "$RUN_DIR"

if [ -f "$PID_FILE" ]; then
  OLD_PID=$(cat "$PID_FILE" 2>/dev/null || true)
  if [ -n "${OLD_PID:-}" ] && kill -0 "$OLD_PID" 2>/dev/null; then
    echo "检测到 AI 网关已经在运行，PID=${OLD_PID}"
    echo "如需重启，请先执行：kill ${OLD_PID}"
    exit 1
  fi
  rm -f "$PID_FILE"
fi

if [ ! -f "$SCRIPT_DIR/.env" ]; then
  echo "未找到 .env 文件，请先在当前目录配置 DeepSeek 相关参数。"
  exit 1
fi

find_conda_bin() {
  if command -v conda >/dev/null 2>&1; then
    command -v conda
    return 0
  fi

  if [ -x "$HOME/miniconda3/bin/conda" ]; then
    echo "$HOME/miniconda3/bin/conda"
    return 0
  fi

  if [ -x "$HOME/anaconda3/bin/conda" ]; then
    echo "$HOME/anaconda3/bin/conda"
    return 0
  fi

  return 1
}

CONDA_BIN=$(find_conda_bin || true)

if [ -z "${CONDA_BIN}" ]; then
  echo "未找到 conda 可执行文件，请先确认 conda 已安装并加入 PATH。"
  exit 1
fi

nohup "$CONDA_BIN" run --no-capture-output -n "$CONDA_ENV_NAME" \
  python -m uvicorn "$APP_MODULE" --host "$HOST" --port "$PORT" >"$LOG_FILE" 2>&1 &
NEW_PID=$!
echo "$NEW_PID" >"$PID_FILE"

sleep 2

if kill -0 "$NEW_PID" 2>/dev/null; then
  echo "AI 网关启动成功"
  echo "运行端口：${PORT}"
  echo "进程 PID：${NEW_PID}"
  echo "日志文件：${LOG_FILE}"
  echo "健康检查：http://127.0.0.1:${PORT}/health"
else
  echo "AI 网关启动失败，请检查日志：${LOG_FILE}"
  tail -n 50 "$LOG_FILE" || true
  exit 1
fi
