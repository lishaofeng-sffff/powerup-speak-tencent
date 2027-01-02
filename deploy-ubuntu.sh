#!/usr/bin/env bash
set -euo pipefail

# PowerUp Speak — Ubuntu 24.04 一键安装与常驻启动脚本（腾讯云轻量应用服务器 / TAT 兼容）
APP_DIR="/opt/powerup-speak"
SERVICE_NAME="powerup-speak"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_USER="${USER:-$(id -un)}"
SUDO=""
if [ "$(id -u)" -ne 0 ]; then
  SUDO="sudo"
fi

echo "==> 1/4 安装文件到 ${APP_DIR} (运行用户: ${RUN_USER}) ..."
${SUDO} mkdir -p "${APP_DIR}"
${SUDO} cp -r "${SRC_DIR}/backend" "${SRC_DIR}/frontend" "${SRC_DIR}/data" "${SRC_DIR}/server.py" "${SRC_DIR}/.env.example" "${APP_DIR}/"
if [ -f "${SRC_DIR}/setup-https.sh" ]; then
  ${SUDO} cp "${SRC_DIR}/setup-https.sh" "${APP_DIR}/"
  ${SUDO} chmod +x "${APP_DIR}/setup-https.sh"
fi

if [ ! -f "${APP_DIR}/.env" ]; then
  ${SUDO} cp "${SRC_DIR}/.env.example" "${APP_DIR}/.env"
  echo "==> 已创建 ${APP_DIR}/.env（如需实时合成全部故事语音，请填入 MINIMAX_API_KEY 后执行 sudo systemctl restart ${SERVICE_NAME}）"
fi

${SUDO} chown -R "${RUN_USER}:${RUN_USER}" "${APP_DIR}"

echo "==> 2/4 检查 Python 3 ..."
PYTHON_BIN="$(command -v python3)"
echo "    Using: ${PYTHON_BIN} ($(${PYTHON_BIN} --version))"

echo "==> 3/4 配置 systemd 后台常驻服务 (${SERVICE_NAME}) ..."
${SUDO} tee "/etc/systemd/system/${SERVICE_NAME}.service" >/dev/null <<EOF
[Unit]
Description=PowerUp Speak (China Direct Edition)
After=network.target

[Service]
Type=simple
User=${RUN_USER}
WorkingDirectory=${APP_DIR}
EnvironmentFile=${APP_DIR}/.env
ExecStart=${PYTHON_BIN} ${APP_DIR}/server.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

${SUDO} systemctl daemon-reload
${SUDO} systemctl enable "${SERVICE_NAME}"
${SUDO} systemctl restart "${SERVICE_NAME}"

echo "==> 4/4 验证本地服务健康状态 ..."
sleep 1.5
curl -fsS http://127.0.0.1:8000/api/health && echo ""
echo ""
echo "✅ PowerUp Speak 部署成功！"
echo "   - 本机地址: http://127.0.0.1:8000"
echo "   - 公网访问: http://119.29.173.17:8000 （请确保腾讯云防火墙已放行 TCP 8000 端口）"
echo "   - 查看日志: sudo journalctl -u ${SERVICE_NAME} -f"
echo "   - 开启 HTTPS（支持手机/电脑麦克风录音）: sudo bash ${APP_DIR}/setup-https.sh 你的域名"
