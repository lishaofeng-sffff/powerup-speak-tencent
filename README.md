# PowerUp Speak（腾讯云中国大陆直连版）

剑桥 Power Up Level 2–3 英式英语朗读练习应用：
- 10 大生活场景、56 篇分级故事，默认 **Normal（2 句）**，支持一键切换 **Hard Mode（3 句）**。
- 生词中英双语释义 + 组合词/短语高亮 + 句末 **Grammar** 语法解析与例句朗读。
- 朗读评分（Words 50% / Pronunciation 40% / Duration 10%）与 5 档鼓励式星级评价（≥90% 5 Stars）。
- 三态音频对比播放（Original / My Recording / Compare：单击播放 → 暂停 → 重播）。
- 零 Google/Firebase 依赖，内置 SQLite 排行榜与 Friend PK；MiniMax `speech-2.8-turbo` 国内直连并内置 Eva 缓存音频。

## 腾讯云（`119.29.173.17`，Ubuntu 24.04）一键部署

1. 在腾讯云轻量应用服务器控制台 → **防火墙**，放行 **TCP `8000`**（配 HTTPS 再放行 **`80`**、**`443`**）。
2. 登录服务器执行：
   ```bash
   git clone https://github.com/lishaofeng-sffff/powerup-speak-tencent.git ~/powerup-speak-cn && cd ~/powerup-speak-cn && bash deploy-ubuntu.sh
   ```
3. 访问：`http://119.29.173.17:8000`
4. （可选）填入 MiniMax API Key：
   ```bash
   nano /opt/powerup-speak/.env
   sudo systemctl restart powerup-speak
   ```
5. （推荐，支持浏览器麦克风录音）绑定已备案域名后一键开启 HTTPS：
   ```bash
   sudo bash /opt/powerup-speak/setup-https.sh 你的域名
   ```

## GitHub Actions 自动部署（可选）

在 GitHub 仓库 `Settings → Secrets and variables → Actions` 中添加：
- `TENCENT_SSH_KEY`：服务器 SSH 私钥
- （可选）`TENCENT_USER`（默认 `ubuntu`）、`TENCENT_HOST`（默认 `119.29.173.17`）

配置后每次 `git push` 到 `main` 分支都会自动拉取最新代码并重启腾讯云服务。
