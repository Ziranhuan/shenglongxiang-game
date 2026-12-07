# 嵊笼乡：剡城寻味

> **一笼包子的温度，一座城市的记忆**  
> **浦客松黑客松 · 游戏赛道项目** ｜ 团队：**包子大王**（彭俊哲、魏焕诚、苑鼎祥、橘子León）

《嵊笼乡：剡城寻味》是一款以浙江嵊州小吃与地方非遗文化为题材的**剧情冒险 + 手作模拟交互游戏**。工科毕业的林小满回到嵊州重开外公的老包子铺，在五岁女孩迟迟、竹编老人、越剧艺人等街坊的陪伴下，一页页拼回被撕成六份的“老面配方”，最终领悟：**老面没有秘方，引子不是面粉做的，是日子养出来的。**

---

## 在线体验（第一章网页试玩 + 实机演示）

- **GitHub Pages 在线试玩地址**：  
  https://ziranhuan.github.io/shenglongxiang-game/
- **GitHub 仓库地址**：  
  https://github.com/Ziranhuan/shenglongxiang-game
- 网页端提供 **第一章完整交互剧情（含 5 步手作小游戏、5 道零惩罚文化问答）**、**AI 伴游桌宠「笼宝」** 以及 **实机演示视频**，手机/电脑扫码即可免下载体验。

---

## 核心特色

- **六章剧情 × 六褶叙事弧线**：从「第一笼包子」到「无法割舍的一切」，融合 **35 个剧情分支** 与 **3 条完整结局**。
- **五大特色小游戏 + 双「对质」推理**：涵盖五步手作（和面/调馅/制皮/包馅/蒸制）、记忆拼合、嵊州拼图、高峰出餐、双路老面醒发温度调控，以及「心灵对质」与「匠人对质」。
- **四项嵊州非遗融入玩法**：嵊州小笼包、竹编、王羲之书法临帖、越剧唱腔化作可操作关卡；文化问答**答错不惩罚**，温柔传递地方文化。
- **AI 伴游桌宠「笼宝」**：12 态多视角立绘状态机 + 本地嵊州小吃知识库 RAG + 智谱 GLM 问答 + `edge-tts` / PTT 语音交互 + 25 条卡关守护提示。
- **自研轻量化引擎 & 全路径测试**：PC 版基于 Python + Tkinter 自研引擎，内置 5 套自动化脚本完成 **44 / 44** 全路径通关验证。

---

## 目录结构

```text
├── 嵊笼乡：剡城寻味第一版/   # 完整 6 章 PC 端游戏源码、资产与测试脚本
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
3. 运行全路径自动化验证：
   ```bash
   python comprehensive_test.py
   ```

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
