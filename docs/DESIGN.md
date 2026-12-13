---
name: 嵊笼乡 · 章节手作模块
description: 食材回应短手势，案台承载工序与陪伴。
colors:
  ink: "#1f2421"
  paper: "#f3ebd8"
  bamboo: "#6f8f72"
  red: "#b84738"
  gold: "#d1a44e"
  board: "#293027"
  story: "#242c23"
  dialogue: "#e7e1cd"
typography:
  headline: {fontFamily: '"STKaiti","KaiTi","Songti SC",serif', fontSize: "24px", fontWeight: 400}
  title: {fontFamily: '"STKaiti","KaiTi","Songti SC",serif', fontSize: "15px", fontWeight: 400, letterSpacing: ".06em"}
  body: {fontFamily: '"PingFang SC","Microsoft YaHei",sans-serif', fontSize: "13px", lineHeight: 1.8}
  reading: {fontFamily: '"PingFang SC","Microsoft YaHei",sans-serif', fontSize: "14px", lineHeight: 1.9}
  label: {fontFamily: '"PingFang SC","Microsoft YaHei",sans-serif', fontSize: "12px", fontWeight: 400}
rounded:
  module: "8px"
  paper-control: "4px"
spacing:
  inset: "24px"
  story-gap: "12px"
components:
  button: {backgroundColor: "#293429", textColor: "{colors.paper}", typography: "{typography.label}", rounded: "{rounded.paper-control}", padding: "0 14px"}
  button-patch: {backgroundColor: "#eadfc5", textColor: "#3c382c", rounded: "{rounded.paper-control}"}
  button-finish: {backgroundColor: "#a63e31", textColor: "{colors.paper}", rounded: "{rounded.paper-control}"}
  note-card: {backgroundColor: "{colors.paper}", textColor: "#393b2e", rounded: "{rounded.paper-control}", padding: "24px"}
  story-band: {backgroundColor: "{colors.story}", textColor: "{colors.dialogue}", padding: "13px 24px"}
---

# Design System: 嵊笼乡 · 章节手作模块

## Overview

**Creative North Star: "手边的老宅案台"**

食材回应一段短手势：按放、搅动、短拉都会改变眼前的食物。程序绘制的木纹、面粉、陶碗和旧纸共同构成厨房的手作感，笼宝在案台下沿接住动作与情绪。

本记录覆盖章节手作模块。依据为 `knead-minigame.js`、`filling-minigame.js`、`wrapper-minigame.js` 及根目录 `制皮试玩.html` 的已交付实现；制皮延续现有厨房语言。

**Key Characteristics:**
- 固定案台承载食材变化，工具留在手边。
- 旧纸与木材的柔和层次，配少量金色和朱红提示。
- 工序状态用短句、食材形变和声音共同表达。

## Colors

### Primary
- **麦金**：焦点轮廓、阶段标记、厚薄截面的当前端点；**朱红**：印记与笼宝表情，收好动作采用同色系深朱红。
### Secondary
- **竹绿**：厨房器物与环境的综合色，随木板、陶器材质出现深浅变化。
### Neutral
- **墨色**承托页面与深边；**旧纸**用于手账、面食和按钮文字；**案台深绿**包裹模块；**对白深绿／对白浅纸**维持底部对白的阅读层次。

**The Material Color Rule.** 食材和工具通过同一材质内的明暗变化表达体积，强调色用于动作线索与状态。

## Typography

楷体／宋体栈用于工序标题、案上题字和手账标题；苹方／微软雅黑栈用于操作、状态和对白。模块标题约（14–15px），手账标题（24px），对白（13px），阅读正文（14px），标签（11–12px）；小屏对白降至（12px）。制皮正文行高为（1.8），手账为（1.9）。

## Layout

工序信息在左上，声音控制在右上，食材居中，器具在侧边，笼宝对白位于模块底部。共享外框圆角、左右内距与对白带；各工序保留自己的画布高度。

制皮采用固定擀皮工位：厚薄截面在面皮上方，擀杖位于面皮下沿，手账和补皮碟分置两侧；八个小点在底部记录覆盖范围。操作按钮与对白依次接在画布后。

制皮画布常规高（570px），容器宽度不超过（599px）时高（580px）；面皮始终居中，小屏缩小边缘器物并收起其长题字。常规左右内距（24px），小屏约（14–16px）；按钮允许换行，手账限高并可滚动。

**The Fixed Workstation Rule.** 制皮的短拉、松手转皮、修补和交接在同一案台完成；截面与面皮同时回应当前这一笔。

## Elevation & Depth

案板用低对比木纹和综合色渐变打底；面皮以不规则轮廓、粉点、透光与软阴影呈现厚薄，擀杖用木纹高光和接触阴影贴住案板。旧纸卡片以柔影浮在工位之上；制皮手账阴影为（0 12px 30px #101b1766）。

## Shapes

模块外框柔角（8px），纸卡和制皮按钮小圆角（4px）；食材、碗口和补片采用自然椭圆与轻微不规则曲线。细边线承担器物轮廓、纸页与区域分隔，木纹和面粉颗粒保留材质细节。

## Components

- **工序控制**：制皮按钮最小高（48px），深绿底与浅纸字；悬停加亮底色并显露金边，键盘焦点使用（2px）金色轮廓。补皮用浅纸底，收好用深朱红底；只在对应状态出现，忙碌时禁用。
- **笼宝对白带**：深绿底、浅纸短句、麦金说话人和线绘头像；制皮头像（38px），对白带常规最小高（76px）、小屏（84px）。对白随动作更新。
- **外公手账**：浅纸小卡、楷体标题、宽松正文和明确收起按钮；打开时暂停手作，收起后回到案台。
- **制皮反馈**：每次有效松手转过（45°），八处覆盖后短暂停留并托起交接。松手线与真实手势共用归一化行程，随起手位置校准；越线后连续增加阻力。薄处沿受力方向柔和透出案板，再从细裂缝渐渐张开，补片留在同一材料位置。减少动态偏好下取消转皮插值与面粉粒子，保留状态反馈。

## Do's and Don'ts

- **Do** 让食材形变、厚薄截面与当前动作保持同步。
- **Do** 保留触屏、鼠标、键盘和“搭把手”入口，以及可见金色焦点。
- **Do** 用案边工具、手账和对白提示可执行的下一步。
- **Don't** 用新的视觉身份覆盖章节既有的厨房材质与配色。
- **Don't** 把试玩调试面板的字体、布局和接口数据扩展为游戏内组件。
