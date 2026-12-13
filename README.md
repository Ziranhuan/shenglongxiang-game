# 嵊笼乡：剡城寻味

> **一笼包子的温度，一座城市的记忆**  
> **浦客松黑客松 · 游戏赛道项目** ｜ 团队：**包子大王**（彭俊哲、魏焕诚、苑鼎祥、文德武）

《嵊笼乡：剡城寻味》是一款以浙江嵊州小吃与地方非遗文化为题材的**剧情冒险 + 手作模拟交互游戏**。工科毕业的林小满回到嵊州重开外公的老包子铺，在五岁女孩迟迟、竹编老人、越剧艺人等街坊的陪伴下，一页页找回外公留下的配方和日常记忆。她慢慢发现，想复刻的味道里，也藏着外公记得她的口味、等她回家的心意。外公把手艺留给她，往后怎样生活、做出怎样的包子，则由她自己决定。

---

## 第五步蒸制开笼升级（2026-12-13）

第一章网页与 Python 实机现已接入同一版「蒸制开笼」：推拉老灶风门后开始蒸制，温火约 16 秒、弱火最多 18 秒熟透；熟后锁定结果，再揭盖散雾、近看六只、咬开主包，最后收下这一笼。面皮厚薄、破洞与浅补丁、收褶和馅料状态承接前四步，酱油只改变熟馅色泽。网页刷新和桌面重进均可恢复未完成的蒸制。

独立体验为 [蒸制试玩.html](蒸制试玩.html)。网页内核 [docs/steam-minigame.js](docs/steam-minigame.js) 由 `node tools/sync-steam-web.cjs` 从 HTML 同步，入口为 `mountSteamMinigame(container, options)`；提供 `getState / getMetrics / setMuted / restart / destroy`，通过 `onProgress` 保存、`onComplete(quality, metrics)` 完成。桌面沿用现有 WebView2 桥接。验证包括 38 项玩法检查、30 项网页与真实 Tk/WebView2 章节接入检查，以及 Python 材料存档契约测试。

## 最新实机演示图片（2026-12-12）

已整理 [22 张电脑端新实机图片](docs/assets/screenshots/20261212/README.md)，覆盖第一章五步手作与成品、第二章食材连连看与心灵对质、古镇剧情、蒸笼盖拓印和笼宝问答。全部为 1600 × 900 PNG、每张小于 5 MiB；[推荐上传总览](docs/assets/screenshots/20261212/overview.jpg)标出其中 14 张。

## 参赛资料（2026-12-12 更新）

团队为「包子大王」：**彭俊哲、魏焕诚、苑鼎祥、文德武**。商业计划书已加入封面，更新四人团队和当前项目进度，覆盖六章桌面源码、已上线的第一章网页试玩、五步手作、动态成品、伴游桌宠与后续用户验证安排。

![项目卡片封面](docs/assets/brand/project-card-1600x900.png)

| 资料 | 下载 | 规格 |
| --- | --- | --- |
| 商业计划书 | [PDF](docs/downloads/嵊笼乡：剡城寻味商业计划书.pdf) | 29 页，8.17 MiB，含用户提供的封面 |
| 项目卡片封面 | [PNG](docs/assets/brand/project-card-1600x900.png) | 1600 × 900，1.20 MiB |
| Logo 横版 | [米白底 PNG](docs/assets/brand/logo-1600x900-opaque.png) · [透明 PNG](docs/assets/brand/logo-1600x900.png) · [SVG](docs/assets/brand/logo.svg) | 1600 × 900 |
| Logo 方形版 | [米白底 PNG](docs/assets/brand/logo-1024x1024-opaque.png) · [透明 PNG](docs/assets/brand/logo-1024x1024.png) | 1024 × 1024 |
| 展示海报上传版 | [PNG](docs/assets/brand/poster-upload.png) | 1900 × 2687，4.74 MiB，保留完整竖版内容 |
| 商业计划书封面原图 | [PNG](docs/assets/brand/business-plan-cover.png) | 1090 × 1550 |

卡片封面的主体和文字位于中央 4:3 范围（x=200–1400）。横版 Logo 专为“先上传 1600 × 900，再裁成方形”的流程调整：主体位于中央 900 × 900 区域（x=350–1250），居中裁切后保留完整字标、英文与印章；可参考[方形裁切预览](docs/assets/brand/logo-square-crop-preview.png)。PNG 均小于 5 MiB，商业计划书小于 10 MiB。项目进度更新至 2026-12-12，封面保留原图中的 2026.11 日期。

## 在线体验（第一、二章网页试玩 + 实机演示）

2026-12-13：第一章收褶已同步网页与 PC 实机。两端使用同一套柔软包肚、渐淡褶纹和涡旋顶心，保留落馅、续捏、补缝、按住封口与 v3 成品参数；补缝按下即反馈，260ms 贴合，提前松手回弹。实机直接读取根目录 `收褶试玩-视觉重做.html`；网页模块由 `node tools/sync-pleat-web.cjs` 从该文件同步。两端剧情交接验证见 `tests/pleat-deployment.test.cjs`。

- **GitHub Pages 在线试玩地址**：  
  https://ziranhuan.github.io/shenglongxiang-game/
- **GitHub 仓库地址**：  
  https://github.com/Ziranhuan/shenglongxiang-game
- 网页端提供 **第一章完整交互剧情**：五步手作、非阻断厨房见闻、动态六只成品、品尝、油纸便签两种收纳选择与张思铭登场；还可使用本地知识库伴游桌宠「笼宝」并观看实机演示视频。直奔厨房完成后也能继续章末故事。
- **第二章「会打招呼的包子」**已接入同一网页：可以从封面直接选择，也能在第一章完成后携带手作结果继续。包含迟迟剧情、七味食材三轮翻牌配对、三轮心灵对质、可选崇仁古镇支线与蒸笼盖拓印，直到张思铭的章末对话。电脑和手机均可操作；拓印支持按住涂抹或点按「轻涂一笔」，对质选错三次会给出剧情提示后重试。
- 两章共用浏览器本地存档；「章节选择」保留当前进度，「继续上次进度」恢复剧情、已配对食材、拓印和对质重试状态。开始新的章节会建立新一局进度。
- 第二章的人物显示已校正：迟迟和妈妈以对白出场，撤下此前错配的通用剪影；工程师幻影沿用小满本人的认真、若有所思和意外立绘。相邻剧情的角色图片会提前加载。规则保存在章节导出脚本中，重新导出会保留这一安排。
- “完整版实机影像”后提供 **“玩法与剧情掠影”**：三张游戏原有剧情 CG（外公示范、第一笼开盖、老铺重开），搭配调馅、新版连续收褶、心灵对质实机画面。调馅与“捏出二十二褶”提供循环动画 WebP；新版收褶约 16 秒、96 KB，展示落馅、提边叠出 22 褶、抬手续捏与拧紧顶心，静态封面和高清图也同步更新。收褶动图离开视口或切到后台时恢复静态图。动画遵守减少动态效果设置，并保留响应式静态图与高清放大图；支持方向键、触屏滑动与 Esc 关闭。CG 保留完整画面，不放大源素材；来源记录在 `docs/assets/gallery/provenance.json`。

新版收褶展示可先运行 `node tools/record-pleating-gallery.cjs`，再运行 `python tools/encode-pleating-gallery.py` 重新录制与编码；电脑、手机、静态回退及大图浏览验证见 `tests/gallery-pleating.test.cjs`。

## 本地运行网页试玩

第二章三处交互现由网页与 PC 实机共用 `docs/chapter2-minigames.js` 和 `docs/chapter2-minigames.css`：七味插画翻牌与收集拼图、两步亮证与破绽演出、连续石墨笔触拓印。所有新增插画和声音均在本地生成。桌面需保留完整仓库目录，`html_cooking_host.py` 会直接读取这些文件；修改后两端同时生效。

第二章进度保存在原存档的 `chapter2_progress[nodeId]`，对质失误保存在 `confrontation_misses[nodeId]`。网页刷新、桌面返回菜单后继续均可恢复。无 WebView2 时自动进入可完整通关的 Tkinter 玩法；设置 `SLX_DISABLE_WEBVIEW2=1` 可主动验证降级。拓印节点已规范为 `steamer_rubbing`。操作与验证命令见 [第二章共用交互说明](docs/CHAPTER2-INTERACTIONS.md)。

在项目根目录启动静态服务器：

```bash
python -m http.server 8000
```

浏览器打开 **http://localhost:8000/docs/**。网页通过 `fetch` 读取章节 JSON，请使用这个本地 HTTP 地址，直接双击网页文件可能被浏览器的本地文件策略拦截。停止服务器可在终端按 `Ctrl+C`。

第一章支持电脑鼠标与手机单指触屏：

- 和面：调水粉后按住面团、松手看三次回弹；材料可补救。
- 调馅：按住调料瓶控量，过量可加肉；顺时针画圈上劲，反搅后还能恢复。
- 制皮：握住下方擀杖，朝自己短拉，八笔自动转皮；中心误触无损，薄洞可贴补。
- 收褶：固定圆环走一圈生成 22 道褶纹，也可六段点捏；没有踩点或超时失败。
- 蒸制：风门加减火，熟度完成后揭盖；六只包子按五步最终材料状态绘制，不固定生成坏笼。

和面后发酵、包好后醒发以短转场交代。王羲之、越剧、老面、溪滩榨面、竹编五项知识随厨房动作出现，成品与章末可回看；没有前置考试、文化积分门槛或全对成就。手机可在同一局域网通过电脑的局域网 IP 加 `:8000/docs/` 访问。

网页各步保留 `SLXMiniGames.mount(container, step, { craftBonus, node, metrics, onPetReact, onComplete })` 接口，结束时返回原始 `metrics` 与 `quality`，再自然推进；`buildBasketState`、`getBasketReview`、`renderBasketCanvas` 供成品回看复用。桌面版第一章直接载入项目根目录的和面、调馅、制皮与收褶 HTML，画面和手势与对应独立试玩相同；完成后回传材料、评分与剧情路线。蒸制、开笼及六只成品沿用桌面实现。新版截图与验证记录见 [第一章视觉升级说明](新版实机截图-20261210/升级说明.md)。

### 桌面直接复用 HTML 与新版和面（2026-12-11）

桌面四道工序分别读取 `和面试玩.html`、`调馅试玩.html`、`制皮试玩.html`、`收褶试玩-视觉重做.html`，在与游戏画布对齐的内嵌浏览器场景中运行。试玩外层的调试参数收起，保留游戏操作，并提供“再试一次”“继续”和“返回主菜单”。请保留完整仓库目录；直接改对应 HTML 后，下一次进入工序即使用新版本。

完成回调写入原有 `craft_metrics` 和存档，面皮破洞不会被收褶结果覆盖；重进未完成工序可恢复材料与制作进度。桌面依赖 `requirements.txt` 中的 `pywebview` 和系统 WebView2；蒸制继续读取四步材料绘制成品。

网页第一章与独立和面试玩共用 `docs/knead-minigame.js`：添水或补粉、按压回弹，再点击或拖动湿布完成；电脑和手机都可操作。在线入口为上方 GitHub Pages 地址。

### 第三步制皮升级（2026-12-11）

双击 [制皮试玩.html](制皮试玩.html) 可单独试玩；第一章网页也已接入同一模块。握住面皮下方的擀杖，朝自己短拉后松手，面皮自动转 45°；八笔覆盖一圈。厚薄随行程变化，过薄先透光，继续停留才会出现小洞。点补皮可接好薄处，补丁和各处厚薄会保留到主包成品。

支持鼠标、单指触屏及键盘：空格轻擀一笔、P 补皮、N 翻手账、Enter 收好、M 静音。“搭把手”与手势使用同一材料规则。八笔后静止交接，继续操作或翻手账会延后交接。

独立模块为 `docs/wrapper-minigame.js`，入口 `mountWrapperMinigame(container, options)` 返回 `destroy / getState / setMuted`。输出保留 `wrapperEdge[8]`、`wrapperHoles`、`rollCount` 和最终 `quality`，与现有成品接口兼容。浏览器交互验证见 `tests/wrapper-interaction.test.cjs`。

网页第一章和 Python 实机内嵌场景均使用这版制皮：到线松手保留合适厚度，薄处柔和透光，过拉后才渐渐张开裂口。实机已验证短拉、破皮、贴补、退出后恢复进度，以及完成后返回 `s3_good` 剧情；材料与浅补丁写入原存档。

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
├── docs/                     # GitHub Pages 静态官网 + 第一、二章 Web 试玩版
├── 海报设计/                 # A3 展示海报源码、印刷版 PDF、300 DPI PNG 与二维码工具
├── docs/downloads/            # 更新后的商业计划书（含封面）
└── README.md
```

第二章网页数据与素材从桌面版导出：`python docs/build_web_assets.py --chapter2`。该命令保留第一章网页的独立调整，生成 `docs/data/chapter2.json` 和原有游戏素材的 WebP 版本，来源记录在 `docs/assets/chapter2/provenance.json`。浏览器验证为 `tests/chapter2-web.test.cjs`，覆盖两种屏宽、主线与古镇支线、选错重试、小游戏存档恢复及第一章衔接。

---

## 本地运行完整版（PC 端 6 章全流程）

1. Windows 安装 **Python 3.10+**、**Microsoft Edge WebView2 Runtime**，再安装游戏依赖（`Pillow` 和 `pywebview`）：
   ```bash
   pip install -r "嵊笼乡：剡城寻味第一版/requirements.txt"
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
