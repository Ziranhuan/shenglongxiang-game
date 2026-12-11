# 嵊笼乡：剡城寻味

> **一笼包子的温度，一座城市的记忆**  
> **浦客松黑客松 · 游戏赛道项目** ｜ 团队：**包子大王**（彭俊哲、魏焕诚、苑鼎祥、文德武）

《嵊笼乡：剡城寻味》是一款以浙江嵊州小吃与地方非遗文化为题材的**剧情冒险 + 手作模拟交互游戏**。工科毕业的林小满回到嵊州重开外公的老包子铺，在五岁女孩迟迟、竹编老人、越剧艺人等街坊的陪伴下，一页页找回外公留下的配方和日常记忆。她慢慢发现，想复刻的味道里，也藏着外公记得她的口味、等她回家的心意。外公把手艺留给她，往后怎样生活、做出怎样的包子，则由她自己决定。

---

## 在线体验（第一章网页试玩 + 实机演示）

- **GitHub Pages 在线试玩地址**：  
  https://ziranhuan.github.io/shenglongxiang-game/
- **GitHub 仓库地址**：  
  https://github.com/Ziranhuan/shenglongxiang-game
- 网页端提供 **第一章完整交互剧情**：五步手作、非阻断厨房见闻、动态六只成品、品尝、油纸便签两种收纳选择与张思铭登场；还可使用本地知识库伴游桌宠「笼宝」并观看实机演示视频。直奔厨房完成后也能继续章末故事。
- “完整版实机影像”后提供 **“玩法与剧情掠影”**：三张游戏原有剧情 CG（外公示范、第一笼开盖、老铺重开），搭配调馅、连续收褶、心灵对质三张实机图。页面采用大 CG、两张手作细节图、两张小 CG 和宽幅对质图的错落排版，只保留短标题与类型，来源和说明在大图中查看；支持方向键、触屏滑动与 Esc 关闭。调馅实机录制制成 21 秒响应式动画 WebP 预览，遵守访客的减少动态效果设置，并保留静态高清放大图；其余图片也使用响应式 WebP 与延迟加载。CG 保留完整画面，不放大源素材；来源记录在 `docs/assets/gallery/provenance.json`。

## 本地运行第一章网页

在项目根目录启动静态服务器：

```bash
python -m http.server 8000
```

浏览器打开 **http://localhost:8000/docs/**。网页通过 `fetch` 读取章节 JSON，请使用这个本地 HTTP 地址，直接双击网页文件可能被浏览器的本地文件策略拦截。停止服务器可在终端按 `Ctrl+C`。

第一章支持电脑鼠标与手机单指触屏：

- 和面：调水粉后按住面团、松手看三次回弹；材料可补救。
- 调馅：按住调料瓶控量，过量可加肉；顺时针画圈上劲，反搅后还能恢复。
- 制皮：外圈短推、自动转皮，中心误触无损，薄洞可贴补。
- 收褶：固定圆环走一圈生成 22 道褶纹，也可六段点捏；没有踩点或超时失败。
- 蒸制：风门加减火，熟度完成后揭盖；六只包子按五步最终材料状态绘制，不固定生成坏笼。

和面后发酵、包好后醒发以短转场交代。王羲之、越剧、老面、溪滩榨面、竹编五项知识随厨房动作出现，成品与章末可回看；没有前置考试、文化积分门槛或全对成就。手机可在同一局域网通过电脑的局域网 IP 加 `:8000/docs/` 访问。

网页各步保留 `SLXMiniGames.mount(container, step, { craftBonus, node, metrics, onPetReact, onComplete })` 接口，结束时返回原始 `metrics` 与 `quality`，再自然推进；`buildBasketState`、`getBasketReview`、`renderBasketCanvas` 供成品回看复用。桌面版第一章也已接入五步手作与统一视觉：按压回弹、顺时针搅拌、外圈擀皮、连续22褶和蒸制开笼均在正式游戏中运行；安装 Pillow 后使用新版抗锯齿渲染，缺少 Pillow 时保留 Canvas 兜底画面。新版截图与验证记录见 [第一章视觉升级说明](新版实机截图-20261210/升级说明.md)。

---

## 核心特色

- **六章剧情 × 六褶叙事弧线**：从「第一笼包子」到「无法割舍的一切」，融合 **35 个剧情分支** 与 **3 条完整结局**。
- **五大特色小游戏 + 双「对质」推理**：涵盖五步手作（和面/调馅/制皮/包馅/蒸制）、记忆拼合、嵊州拼图、高峰出餐、双路老面醒发温度调控，以及「心灵对质」与「匠人对质」。
- **地方文化融入手作与剧情**：小笼包、竹编、王羲之相关文化与越剧在厨房物件、地方见闻和后续关卡里出现。第一章不弹文化选择题，读到多少都能完整体验故事。
- **AI 伴游桌宠「笼宝」**：12 态多视角立绘状态机 + 本地嵊州小吃知识库 RAG + 智谱 GLM 问答 + `edge-tts` / PTT 语音交互 + 25 条卡关守护提示。
- **自研轻量化引擎**：PC 版基于 Python + Tkinter 自研引擎，支持全屏自适应渲染、剧情交互与手作模拟玩法。

---

## 目录结构

```text
├── 嵊笼乡：剡城寻味第一版/   # 完整 6 章 PC 端游戏源码与资产
├── docs/                     # GitHub Pages 静态官网 + 第一章 Web 试玩版
├── 海报设计/                 # A3 展示海报源码、印刷版 PDF、300 DPI PNG 与二维码工具
├── 《嵊笼乡：剡城寻味》商业计划书（无封面版.pdf
└── README.md
```

---

## 本地运行完整版（PC 端 6 章全流程）

1. 确保已安装 **Python 3.10+**（标准库自带 `tkinter`，建议同时安装 `Pillow` 以获得最佳立绘与背景渲染效果）：
   ```bash
   pip install pillow
   ```
2. 启动游戏：
   ```bash
   cd 嵊笼乡：剡城寻味第一版
   python main.py
   ```
   Windows 也可直接双击 [启动游戏.bat](file:///D:/个人项目/包子游戏-浦客松/嵊笼乡：剡城寻味第一版/启动游戏.bat)。

---

## 如何部署到 GitHub Pages 并更新 A3 海报二维码

1. **推送到 GitHub**：在本项目根目录执行：
   ```bash
   git init
   git add .
   git commit -m "feat: upload Shenglongxiang game and Chapter 1 web demo"
   git branch -M main
   git remote add origin https://github.com/Ziranhuan/shenglongxiang-game.git
   git push -u origin main
   ```
2. **开启 GitHub Pages**：进入仓库 **Settings → Pages**，将 Source 设为 `Deploy from a branch`，Branch 选择 `main` / `/docs` 并点击 **Save**。约 1–2 分钟后即可通过 `https://ziranhuan.github.io/shenglongxiang-game/` 在线试玩。
3. **一键生成二维码并重导出 A3 印刷海报**：
   ```bash
   python 海报设计/make_qr.py "https://ziranhuan.github.io/shenglongxiang-game/"
   ```
   脚本会自动生成高清 `海报设计/qr.png`，并重新渲染带正式二维码的 `A3 展示海报印刷版 PDF` 与 `300 DPI PNG`。
