# 第二章共用交互

网页与桌面 WebView2 使用相同的第二章前端代码、样式、程序插画与合成音效。桌面宿主不复制玩法实现，直接从仓库 `docs/` 目录提供共用文件。

| 入口 | 共用实现 | 结算路线 |
| --- | --- | --- |
| `z2_2B_game` / `ingredient_match` | 七味插画、三轮翻牌、常驻故事、食材册回看、圆形拼图 | `z2_2B_001` |
| `z2_2E_round1`、`round2`、`round3` | 陈述破绽、三枚火苗、证据预览、亮证、450ms 命中演出 | `z2_2E_r1_hit`、`r2_hit`、`r3_hit`；三次错误进入各轮 `fail_next` |
| `z2_hide_game` / `steamer_rubbing` | 压纸、连续柔边石墨涂铅、旧木铅笔、揭纸读字 | `z2_hide_002` |

`window.SLXChapter2Games.mount(container, node, options)` 挂载配对或拓印，`mountConfrontation(container, node, options)` 挂载对质；两者返回清理函数，离开时停止动画、音效和事件。

`chapter2_progress[nodeId]` 延续旧结构。配对保留 `{ round, cards, matched, misses, finished }`，另记最后一条食材故事。拓印保留 `{ stage, rubbed, finished }`，增加 80×48 笔触采样用于恢复连续铅痕；15 个区域只统计进度，不用于方块裁切。对质在同一字段记选中证物与已试证物，次数仍使用原 `confrontation_misses`。原 `minigame_results`、`evidence`、质量路线和效果结算沿用各端既有结构。

配对错误停留 750ms 后翻回，不扣命、不限时。七味故事一直显示到下一次配对，也可点击已收集食材回看。对质先点击证物预览，再点「亮出此证」；再次点击选中证物或按 Enter 也可亮证。拓印可用指针涂抹或「轻涂一笔」完成；画布获得键盘焦点后，Space / Enter 执行当前阶段动作。开启减少动态效果时跳过移动演出，保持全部操作和存档。

桌面使用 `pywebview` 与系统 WebView2。返回菜单前按顺序回传最新笔触；每次快照写入原自动存档。WebView2 启动失败时进入 Tkinter 降级，仍提供三轮配对、两步举证和真实排线拓印；可设置环境变量 `SLX_DISABLE_WEBVIEW2=1` 强制使用它。降级画面由 Tk Canvas 绘制，操作、质量和剧情路线一致。

## 运行验证

在根目录安装测试依赖 `npm install --no-save --package-lock=false playwright`，然后运行：

```text
python docs/build_web_assets.py --chapter2
node tests/chapter2-web.test.cjs
node tests/chapter2-desktop.test.cjs
```

网页测试自动启动临时静态服务器，验证 1280×720、960×540、390×844 的整章路线、存档恢复、键盘与触屏操作、至少 48×48 的按钮及横向溢出。桌面测试需要 Windows、pywebview 和 WebView2，会打开真实 Tk 主窗与 WebView2 场景，使用独立临时存档验证回传、恢复、三轮对质和章末张思铭对话，不改动玩家存档。

在桌面源码目录运行：

```text
python -m unittest test_chapter2_native test_html_cooking
```

该测试使用真实 Tk Canvas 验证强制降级玩法与恢复，并比对导出 JSON 中每个第二章节点的玩法、路线、证物和配置。图像与结果记录输出到 `.impeccable/review-chapter2/`。

提交时同时包含共用 JS / CSS、`chapter2-desktop.js`、网页接入、桌面宿主、`chapter2_native.py`、内容节点和导出 JSON。GitHub Pages 从 `docs/` 提供网页；PC 运行 `嵊笼乡：剡城寻味第一版/main.py` 并保留同一份 `docs/`。不应从另一个目录复制旧版小游戏。
