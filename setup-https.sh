#!/usr/bin/env bash
set -euo pipefail

# PowerUp Speak — Nginx + Let's Encrypt 一键配置 HTTPS（浏览器录音必需）
# 用法: sudo bash /opt/powerup-speak/setup-https.sh speak.yourdomain.com

if [ $# -lt 1 ]; then
  echo "用法: sudo bash $0 <你的已备案域名>"
  echo "示例: sudo bash $0 speak.example.com"
  exit 1
fi

DOMAIN="$1"

echo "==> 1/3 安装 Nginx 与 Certbot ..."
sudo apt-get update -y
sudo apt-get install -y nginx certbot python3-certbot-nginx

echo "==> 2/3 写入 Nginx 反向代理配置 (${DOMAIN} -> 127.0.0.1:8000) ..."
sudo tee "/etc/nginx/sites-available/powerup-speak" >/dev/null <<EOF
server {
    listen 80;
    server_name ${DOMAIN};

    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 60s;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/powerup-speak /etc/nginx/sites-enabled/powerup-speak
sudo nginx -t
sudo systemctl reload nginx

echo "==> 3/3 申请免费 HTTPS 证书 ..."
sudo certbot --nginx -d "${DOMAIN}" --non-interactive --agree-tos --register-unsafely-without-email --redirect

echo ""
echo "✅ HTTPS 配置完成！现在可以通过 https://${DOMAIN} 访问并正常使用麦克风录音。"
