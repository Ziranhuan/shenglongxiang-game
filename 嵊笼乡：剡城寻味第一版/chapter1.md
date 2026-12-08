# 《嵊笼乡：剡城寻味》第一章 · 第一笼包子

## 完整游戏制作脚本 v1.0

**文档类型**：剧情、关卡、玩法、演出、音频、美术、UI、程序联动制作稿
**首章目标时长**：关键路径 30-45 分钟
**章节范围**：从序幕动画到张思铭敲门定格

---

## 一、章节概览

| 项目 | 内容 |
|---|---|
| 剧情主题 | 工科毕业生林小满在外公去世后发现缺页食谱，决定尝试做一笼包子。第一笼失败，张思铭登场质疑"这不是林叔的包子"。 |
| 建议时长 | 30-45 分钟 |
| 主要场景 | 序幕：城市出租屋、嵊州老宅、外公厨房；交互：外公老厨房 |
| 出场角色 | 林小满（玩家）、外公（遗物/回忆）、张思铭（章末登场） |
| 解锁内容 | 五步制作小笼包、五道文化问答、缺页食谱伏笔、露馅哲学伏笔 |
| 承接 | 章末张思铭一句"这不是林叔的包子"——画面定格，引导玩家进入第二章崇仁古镇 |

---

## 二、开场序幕·非交互动画/旁白

### 画面一：城市出租屋·迷茫

**背景**：城市高楼间，一个年轻女孩拖着行李箱走在街上，天空灰蒙蒙的。

**旁白**：
> "林小满，工科毕业，投了三十七份简历，石沉大海。"

### 画面二：拒信电话

**背景**：手机屏幕亮起，又是一封拒信。她靠在出租屋的墙上，眼神迷茫。

**旁白**：
> "她不知道自己能做什么，也不知道自己想去哪里。"

### 画面三：老家来电

**背景**：电话铃声响起，来电显示"外婆"。

**电话那头**：
> "小满，你外公……走了。"

林小满握着手机的手停在半空。镜头从她的脸拉远到整个出租屋。

### 画面四：嵊州老宅·整理遗物

**背景**：嵊州老宅，林小满跪坐在外公的房间，整理遗物。阳光从木窗格照进来，灰尘浮动。

**旁白**：
> "外公做了一辈子包子。这本手账，是他一辈子的心血。"

林小满从抽屉深处拿出一本泛黄的笔记本，封面上用钢笔写着——**林氏包子**。

### 画面五：发现缺页

**背景**：她翻开书页，一笔一划都是外公工整的字迹，写着制作小笼包的方式。翻到某一页时，页角缺了一块，撕痕参差不齐。

**特写**：页眉写着"老面配方"。下面是一片空白。

**旁白**：
> "老面的配方……怎么没有？是外公没写，还是被人撕掉了？"

### 画面六：决定

**背景**：林小满合上食谱，望向窗外远处青瓦白墙的老街。她做了一个决定——

**旁白**：
> "她决定，去厨房试试。"

### 标题出现

**标题淡入**：
> **第一章·第一笼包子**

（画面淡入厨房场景）

---

## 三、交互游戏正式开始

### 场景：外公的老厨房

**视觉**：江南老宅厨房，暖黄主色，木质橱柜、砖灶、竹蒸笼，窗外青瓦白墙。

**当前状态**：桌上摊着那本食谱，旁边有一碗已经发酵好的老面？不——缺页，所以没有老面。但食谱上其他配方完整。

**林小满内心独白（自动浮现）**：
> "没有老面……那就先上网查查普通馒头的做法吧。先把包子做出来再说。"

---

## 四、交互流程·五步制作 + 文化问答

整体流程：每一步操作前有一个文化选择题，答对得文化积分，答错显示正确答案，不惩罚。

### 第一步：和面

**操作**：倒面粉、加水、揉面（画圈滑动 5 秒进度条）

**文化问答（拿面粉时）**：
> "嵊州古称'剡县'，下面哪位历史名人曾在嵊州金庭隐居终老？"
>
> 1. 王羲之 ✓
> 2. 苏东坡
> 3. 陆游

答对显示反馈："王羲之晚年定居嵊州金庭，剡县的山水陪他走完最后一段。"

### 第二步：调馅

**操作**：加猪肉、葱、酱油、料酒，搅拌（长按旋转进度）

**文化问答（拿猪肉时）**：
> "越剧最早从哪种民间艺术形式发展而来？"
>
> 1. 落地唱书 ✓
> 2. 京剧
> 3. 黄梅戏

答对显示反馈："越剧从嵊州乡间的'落地唱书'长出来，后来才走向上海。"

### 第三步：制皮

**操作**：搓条、切 12 个剂子、擀皮（每张向外滑动 3 次）

**文化问答（拿擀面杖时）**：
> "嵊州小笼包用传统______发酵法，不加泡打粉。"
>
> 1. 老面 ✓
> 2. 酵母
> 3. 泡打粉

答对显示反馈+伏笔："外公用的就是老面。可是缺页上写的……到底是什么呢？"

### 第四步：包馅

**操作**：包馅、捏 22 个褶（沿边缘顺时针滑动 22 圈，每圈一个褶）→ 顶部收口 → 重复包完 12 个

**文化问答（拿馅料时）**：
> "嵊州还有一样非遗小吃，相传是孝子为母亲研制的，它是？"
>
> 1. 溪滩榨面 ✓
> 2. 油条
> 3. 烧饼

答对显示反馈："溪滩榨面是嵊州非遗，传说是一位孝子为牙口不好的母亲研制的。"

### 第五步：蒸制

**操作**：摆笼、盖盖、点火、等待（15 秒倒计时，可加速）

**文化问答（拿蒸笼时）**：
> "嵊州竹编这样的非遗技艺，通常是怎样传承的？"
>
> 1. 家族世代相传 ✓
> 2. 学校统一教授
> 3. 工厂批量培训

答对显示反馈："就像外公想把做包子的手艺传给你一样。"——伏笔引出第三章竹编爷爷。

### 问答评分

每个问答答对显示知识，答错显示正确答案，不惩罚。5 题全对解锁"文化通"成就。

---

## 五、出笼·品尝动画

蒸笼打开，白气弥漫，一笼包子出现。

林小满尝了一个。

**内心独白**：
> "……好像没有外公做的好吃。"

她低头看着食谱缺页，轻声说：
> "老面，到底差在哪里呢？"

### 互动：柜子夹层里的私人便签

林小满收拾案板时，发现柜门夹层里卡着一张折过几次的油纸。上面是外公的字，几行短短的提醒：

> "阿满不爱吃葱段，切细些。"
> "考试那晚她说不饿，还是留两个，放笼里温着。"
> "醋嫌酸，她那碟里点一点糖。"

纸条背面还有一行：

> "这不算店里的配方。她长大了想换口味，就让她自己调。"

**玩家选择**：
- 【抄到食谱边上】林小满把几行字认真抄下，怕自己记错。
- 【收进围裙口袋】她把油纸折好收起来，指尖在“她那碟”三个字上停了一会儿。

两种选择汇入同一段内心独白：

> "这几行字不能告诉我老面该发多久，却把外公记得的我留在了纸上。"
> "我想找回的……也许不只是那个味道。"

这只是一个尚未说清的念头。林小满仍想先做出一笼像外公的包子。

---

## 六、敲门·剧情触发

**触发**：蒸笼放下后，门口传来敲门声。一个年轻男人推门进来，背着双肩包，工牌挂在脖子上。

### 张思铭登场

> **张思铭**："早上好，听说这家店今天重新开门……"
> （他看到林小满，又看到桌上的包子，愣了一下）
> "小满？"
>
> **林小满**："你怎么认识我？"
>
> **张思铭**："我是张思铭，在外地调来嵊州分公司上班。你外公在的时候，我天天早上来买包子。"
> （他走到柜台前，伸手拿起一个包子）
> "我能尝一个吗？"

**玩家操作**：林小满点头。张思铭拿起一个包子，咬了一口。

**停顿片刻**。

张思铭的表情慢慢凝重下来。

> **张思铭**："小满，这不是林叔的包子吧？"

画面定格。

**字幕淡入**：

> 第一章·第一笼包子 · 完

**承接提示**：

> 想知道"林叔的包子"到底差在哪里？
> 去崇仁古镇找一位叫祝小禾的人。

---

## 七、本章新增系统清单

| 系统 | 优先级 | 说明 |
|---|---|---|
| 五步制作（和面/调馅/制皮/包馅/蒸制） | P0 | 核心玩法，每步前置文化问答 |
| 文化问答（5 题） | P0 | 温柔传递嵊州文化，不惩罚 |
| 外公私人便签互动 | P0 | 通过外公记得小满的饮食习惯，引出家庭情感线与“允许她做自己的版本” |
| 缺页食谱伏笔 | P0 | 章末展示缺页，引导玩家寻找 |
| 张思铭出场 | P0 | 章末触发"这不是林叔的包子" |

---

## 八、本章所需立绘清单

| 角色 | 需要的表情/状态 | 用途 |
|---|---|---|
| 林小满 | 城市出租屋迷茫、接电话愣住、整理遗物、发现缺页、决心、厨房专注、品尝失望 | 序幕+交互全程 |
| 外公（遗物中） | 食谱手账封面、缺页特写、毛笔菜单字"心要热手要稳" | 仅物品特写，不需人物立绘 |
| 张思铭 | 进门愣住、尝包子凝重、定格发问 | 章末客串 |

### 辅助素材

- 城市出租屋灰蒙蒙的窗外街景
- 嵊州老宅木窗格阳光透进来
- 泛黄的食谱手账封面"林氏包子"
- 缺页特写（页眉"老面配方"+撕痕）
- 外公厨房暖黄水彩全景
- 五种食材（面粉、猪肉、葱、酱油、蒸笼）的小图标

---

## 九、AI 图像生成提示词（立绘）

### 9.1 林小满·序幕（城市出租屋迷茫）

```
character concept art, young Chinese woman around 22 years old, recently
graduated engineering student, short practical haircut, slightly messy,
tired eyes with dark circles, wearing a faded hoodie, dragging a suitcase
through a grey urban street, hunched shoulders, lost expression,
semi-realistic illustration with soft cel-shading, muted cool color palette,
modern Chinese city background with tall residential buildings, transparent
background, game character sprite, clean silhouette
```

**负面**：`no photorealistic skin texture, no real celebrity likeness, no smile, no bright colors`

### 9.2 林小满·厨房专注

```
character concept art, young Chinese woman in her 20s, focused expression,
rolling up sleeves, standing at a wooden kitchen counter with flour on her
apron, hands kneading dough, warm yellow kitchen lighting from a brick stove,
semi-realistic illustration, soft cel-shading, warm muted palette, traditional
Jiangnan old house kitchen with bamboo steamer visible, transparent background,
game character sprite, clean silhouette
```

### 9.3 张思铭·尝包子凝重

```
character concept art, young Chinese man around 25 years old, neat short
hair, wearing a casual shirt with a lanyard ID badge, holding a small baozi
in one hand, paused mid-bite, expression slowly turning serious and
concerned, slight furrowed brows, soft morning light, semi-realistic
illustration with soft cel-shading, warm muted palette, traditional Chinese
kitchen counter in background, transparent background, game character
sprite, clean silhouette
```

### 9.4 食谱手账封面（物品特写）

```
game asset, aged yellowed notebook cover, calligraphy title "林氏包子" in
faded ink, worn leather corners, lying on a wooden desk with dust motes in
warm sunlight, close-up still life, semi-realistic illustration with soft
cel-shading, warm muted palette, traditional Jiangnan house interior,
transparent background, no text watermark
```

### 9.5 缺页特写（关键道具）

```
game asset, close-up of an opened aged notebook, page header reads "老面配方"
in brush calligraphy, below is a torn blank space with jagged edges, soft
sunlight through wooden window lattice casting shadows on the page,
semi-realistic illustration, soft cel-shading, warm yellow palette,
transparent background, no text watermark
```
