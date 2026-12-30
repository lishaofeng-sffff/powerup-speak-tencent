# PowerUp Speak — 腾讯云轻量应用服务器（Ubuntu 24.04）部署指南

本版本为**中国大陆直连版**：
- **零 Google / Firebase 依赖**：完全移除 `gstatic.com` 与 Google 登录，国内秒开。
- **内置 SQLite 数据库**：成绩排行榜与 Friend PK 链接直接保存在服务器 `data/powerup.db`。
- **MiniMax `speech-2.8-turbo` 国内直连**：默认指向国内节点 `https://api.minimaxi.com`，且已内置 10 个场景首篇 Eva 语音缓存（不填 Key 也可直接播放）。
- **零 Python 第三方依赖**：直接使用 Ubuntu 24.04 自带 Python 3.12 标准库运行。

---

## 第一步：在腾讯云控制台放行端口

登录腾讯云轻量应用服务器控制台 → 选择实例（`119.29.173.17`，广州六区）→ **防火墙** → 添加规则：
- 放行 **TCP `8000`**（IP 直连访问）
- 若绑定域名开 HTTPS，同时放行 **TCP `80`** 和 **TCP `443`**

---

## 第二步：上传并一键部署

将 `powerup-speak-cn.tar.gz` 上传到服务器（例如用 `scp` 或腾讯云控制台自带的文件上传）：

```bash
scp powerup-speak-cn.tar.gz ubuntu@119.29.173.17:~/
```

登录服务器后解压并执行一键脚本：

```bash
ssh ubuntu@119.29.173.17
tar -xzf powerup-speak-cn.tar.gz
cd powerup-speak-cn
bash deploy-ubuntu.sh
```

看到 `✅ PowerUp Speak 部署成功！` 后，即可通过浏览器访问：
- `http://119.29.173.17:8000`

---

## 第三步（可选）：填入 MiniMax API Key（开启全部 56 篇实时语音）

```bash
nano /opt/powerup-speak/.env
# 将你的 Key 填入 MINIMAX_API_KEY=sk-...
sudo systemctl restart powerup-speak
```

新生成的语音会自动永久缓存到 `/opt/powerup-speak/data/tts_cache`，同一句子只扣费一次。

---

## 第四步（推荐）：绑定域名并开启 HTTPS（手机/电脑麦克风录音必需）

> 现代浏览器出于安全限制，在公网 IP (`http://119.29.173.17:8000`) 下会禁用网页麦克风录音；绑定已备案域名并开启 HTTPS 后即可在 Safari / Chrome 正常录音打分。

将你的域名 A 记录解析到 `119.29.173.17`，然后在服务器执行：

```bash
sudo bash /opt/powerup-speak/setup-https.sh 你的域名
```

完成后即可通过 `https://你的域名` 直接分享给朋友（5 人以内非常流畅）。
