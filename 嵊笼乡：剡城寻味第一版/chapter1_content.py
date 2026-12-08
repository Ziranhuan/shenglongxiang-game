"""《嵊笼乡：剡城寻味》第一章剧情节点。
按照 chapter1.md 脚本设计：序幕→五步制作+文化问答→品尝→张思铭登场。
"""


STORY = {
    # ========== 序幕·非交互动画 ==========

    # 画面一：城市出租屋·迷茫
    "c001": {
        "bg": "shop_exterior",
        "brightness": 0.5,
        "speaker": "旁白",
        "portrait": "",
        "text": "林小满，工科毕业，投了三十七份简历，石沉大海。",
        "next": "c002",
    },
    # 画面二：拒信电话
    "c002": {
        "bg": "shop_exterior",
        "brightness": 0.5,
        "speaker": "旁白",
        "portrait": "",
        "text": "手机屏幕亮起，又是一封拒信。她靠在出租屋的墙上，眼神迷茫。她不知道自己能做什么，也不知道自己想去哪里。",
        "next": "c003",
    },
    # 画面三：老家来电
    "c003": {
        "bg": "shop_exterior",
        "brightness": 0.5,
        "speaker": "外婆",
        "portrait": "外婆",
        "emotion": "电话",
        "text": "小满，你外公……走了。",
        "next": "c004",
    },
    # 画面四：嵊州老宅·整理遗物
    "c004": {
        "bg": "shop_interior",
        "brightness": 0.65,
        "speaker": "旁白",
        "portrait": "",
        "text": "嵊州老宅，林小满跪坐在外公的房间，整理遗物。阳光从木窗格照进来，灰尘浮动。外公做了一辈子包子。这本手账，是他一辈子的心血。",
        "next": "c005",
    },
    # 画面五：发现缺页
    "c005": {
        "bg": "shop_interior",
        "brightness": 0.65,
        "speaker": "旁白",
        "portrait": "",
        "text": "她翻开书页，一笔一划都是外公工整的字迹。翻到某一页时，页角缺了一块，撕痕参差不齐。页眉写着「老面配方」，下面是一片空白。",
        "next": "c006",
    },
    "c006": {
        "bg": "shop_interior",
        "brightness": 0.65,
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "疑惑",
        "text": "老面的配方……怎么没有？是外公没写，还是被人撕掉了？",
        "next": "c006a",
    },
    # 画面五·补：迟疑
    "c006a": {
        "bg": "shop_interior",
        "brightness": 0.62,
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "迟疑",
        "text": "（手指摩挲着缺页的撕痕）……我是不是该回城里接着投简历？外公这个摊子，我一个人撑得起来吗？",
        "next": "c006b",
    },
    # 画面五·补：权衡
    "c006b": {
        "bg": "shop_interior",
        "brightness": 0.65,
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "权衡",
        "text": "（目光在食谱与窗外老街之间来回）回城，是三十七份石沉大海的简历；留下，是外公一辈子没说完的那句话。……我得先把包子做出来，才知道自己到底行不行。",
        "next": "c007",
    },
    # 画面六：决定
    "c007": {
        "bg": "shop_interior",
        "brightness": 0.68,
        "speaker": "旁白",
        "portrait": "小满",
        "emotion": "坚决",
        "text": "林小满合上食谱，望向窗外远处青瓦白墙的老街。她做了一个决定——去厨房试试。",
        "next": "c012",
    },

    # c012 由 story.py 注入为标题卡，next 指向 k001

    # ========== 厨房场景·交互开始 ==========
    "k001": {
        "bg": "shop_interior",
        "brightness": 0.75,
        "speaker": "旁白",
        "portrait": "",
        "text": "外公的老厨房。江南老宅厨房，暖黄主色，木质橱柜、砖灶、竹蒸笼，窗外青瓦白墙。桌上摊着那本食谱，旁边没有老面——缺页了。",
        "next": "k002",
    },
    "k002": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "思索",
        "text": "没有老面……那就先上网查查普通馒头的做法吧。先把包子做出来再说。",
        "next": "k003",
    },
    "k003": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "她翻开食谱，从第一步开始。每一步旁边都有外公的批注，字迹温和而工整。",
        "next": "s1_intro",
    },

    # ========== 第一步：和面 ==========
    "s1_intro": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "挽袖",
        "text": "第一步，和面。倒面粉、加水、揉面。外公写的是「轻重有度，感受面的脾气」。",
        "next": "s1_qa",
    },
    "s1_qa": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "嵊州文化问答①：嵊州古称'剡县'，下面哪位历史名人曾在嵊州金庭隐居终老？",
        "feedback": "正确答案：王羲之。王羲之晚年定居嵊州金庭，剡县的山水陪他走完最后一段。",
        "choices": [
            {
                "text": "王羲之",
                "next": "s1_game",
                "effects": {"craft": 1, "city_taste": 1, "flag_add": "文化通·一"},
                "primary": True,
            },
            {
                "text": "苏东坡",
                "next": "s1_game",
            },
            {
                "text": "陆游",
                "next": "s1_game",
            },
        ],
    },
    "s1_game": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "倒面粉、加水、揉面。看准力度指针进入金色区域时点击或按空格，完成三次揉压。",
        "action": {
            "type": "minigame",
            "id": "tutorial_basket",
            "gameplay": "cooking_step",
            "game_config": {
                "step": "knead",
                "instruction": "看准金色力度区域，点击或按空格完成三次揉压，让面团从粗糙变得光滑。",
            },
            "routes": {
                "perfect": {"next": "s1_good", "effects": {"craft": 2, "steam": 1}},
                "pass": {"next": "s1_ok", "effects": {"craft": 1, "steam": 1}},
                "miss": {"next": "s1_miss", "effects": {"steam": 1}},
            },
        },
    },
    "s1_good": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "松气",
        "text": "面团光滑了，按下去慢慢回弹。好像有点感觉了。",
        "next": "s2_intro",
    },
    "s1_ok": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "一般",
        "text": "面团勉强成形，不过比外公揉的差远了——他的面团像有生命似的。",
        "next": "s2_intro",
    },
    "s1_miss": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "苦笑",
        "text": "太粘了……外公的批注上写「水多了加面，面多了加水」，果然是经验之谈。",
        "next": "s2_intro",
    },

    # ========== 第二步：调馅 ==========
    "s2_intro": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "看食谱",
        "text": "第二步，调馅。加猪肉、葱、酱油、料酒，搅拌。外公写「顺着一个方向搅，馅才不会散」。",
        "next": "s2_qa",
    },
    "s2_qa": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "嵊州文化问答②：越剧最早从哪种民间艺术形式发展而来？",
        "feedback": "正确答案：落地唱书。越剧从嵊州乡间的落地唱书长出来，后来才走向更大的舞台。",
        "choices": [
            {
                "text": "落地唱书",
                "next": "s2_game",
                "effects": {"city_taste": 1, "flag_add": "文化通·二"},
                "primary": True,
            },
            {
                "text": "京剧",
                "next": "s2_game",
            },
            {
                "text": "黄梅戏",
                "next": "s2_game",
            },
        ],
    },
    "s2_game": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "将食材按正确顺序加入，顺时针搅拌至馅料均匀。",
        "action": {
            "type": "minigame",
            "id": "note_puzzle",
            "gameplay": "cooking_step",
            "game_config": {
                "step": "filling",
                "instruction": "按顺序加入猪肉、葱、酱油与料酒，再顺时针搅拌。",
            },
            "routes": {
                "perfect": {"next": "s2_good", "effects": {"craft": 2, "steam": 1}},
                "pass": {"next": "s2_ok", "effects": {"craft": 1, "steam": 1}},
                "miss": {"next": "s2_miss", "effects": {"steam": 1}},
            },
        },
    },
    "s2_good": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "满意",
        "text": "葱香和肉香搅在一起了，闻起来像清晨的铺子。",
        "next": "s3_intro",
    },
    "s2_ok": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "一般",
        "text": "味道出来了，但搅拌的方向搅反了一半，不知道会不会有影响。",
        "next": "s3_intro",
    },
    "s2_miss": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "苦笑",
        "text": "酱油倒多了……外公说「馅咸了救不回来」，只能多包一点了。",
        "next": "s3_intro",
    },

    # ========== 第三步：制皮 ==========
    "s3_intro": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "专注",
        "text": "第三步，制皮。搓条、切12个剂子、擀皮。外公写「中间留骨，边上留路」。",
        "next": "s3_qa",
    },
    "s3_qa": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "嵊州文化问答③：嵊州小笼包用传统______发酵法，不加泡打粉。",
        "feedback": "正确答案：老面。嵊州小笼包用老面发酵，不靠泡打粉；面种要靠日子慢慢养。",
        "choices": [
            {
                "text": "老面",
                "next": "s3_game",
                "effects": {"craft": 1, "flag_add": "文化通·三"},
                "primary": True,
            },
            {
                "text": "酵母",
                "next": "s3_game",
            },
            {
                "text": "泡打粉",
                "next": "s3_game",
            },
        ],
    },
    "s3_game": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "为每一张皮选择最合适的形状和厚薄。中间厚、边缘薄，才能兜住汤汁。",
        "action": {
            "type": "minigame",
            "id": "photo_order",
            "gameplay": "cooking_step",
            "game_config": {
                "step": "wrapper",
                "instruction": "完成三张皮：控制中心厚、边缘薄，给汤汁留出空间。",
            },
            "routes": {
                "perfect": {"next": "s3_good", "effects": {"craft": 2, "steam": 1}},
                "pass": {"next": "s3_ok", "effects": {"craft": 1, "steam": 1}},
                "miss": {"next": "s3_miss", "effects": {"steam": 1}},
            },
        },
    },
    "s3_good": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "满意",
        "text": "皮擀得又圆又匀，中间厚边上薄，像外公说的一样——给汤汁留了路。",
        "next": "s4_intro",
    },
    "s3_ok": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "一般",
        "text": "有几张皮厚薄不一，不过凑合能用。",
        "next": "s4_intro",
    },
    "s3_miss": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "苦笑",
        "text": "皮擀破了……只能重来几张。外公要是看见，肯定会说「手太快，心太急」。",
        "next": "s4_intro",
    },

    # ========== 第四步：包馅 ==========
    "s4_intro": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "专注",
        "text": "第四步，包馅。捏22个褶，顺时针捏，顶部收口。外公写「褶是给汤走的路，不多不少」。",
        "next": "s4_qa",
    },
    "s4_qa": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "嵊州文化问答④：嵊州还有一样非遗小吃，相传是孝子为母亲研制的，它是？",
        "feedback": "正确答案：溪滩榨面。当地相传它是一位孝子为牙口不好的母亲研制的嵊州非遗小吃。",
        "choices": [
            {
                "text": "溪滩榨面",
                "next": "s4_game",
                "effects": {"city_taste": 1, "flag_add": "文化通·四"},
                "primary": True,
            },
            {
                "text": "油条",
                "next": "s4_game",
            },
            {
                "text": "烧饼",
                "next": "s4_game",
            },
        ],
    },
    "s4_game": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "在限时内包完12个包子，每个包子捏出22个褶。",
        "action": {
            "type": "minigame",
            "id": "rush_order",
            "gameplay": "cooking_step",
            "game_config": {
                "step": "pleat",
                "instruction": "完成22褶，分上、下两轮各11褶，最后收紧顶部。",
                "pleats": 22,
                "rounds": 2,
            },
            "routes": {
                "perfect": {"next": "s4_good", "effects": {"craft": 2, "reputation": 1, "steam": 1}},
                "pass": {"next": "s4_ok", "effects": {"craft": 1, "steam": 1}},
                "miss": {"next": "s4_miss", "effects": {"steam": 1}},
            },
        },
    },
    "s4_good": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "满意",
        "text": "12个包子整整齐齐码在竹屉上，褶子虽然不如外公的漂亮，但每一个都没破。",
        "next": "s5_intro",
    },
    "s4_ok": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "一般",
        "text": "有几个包得歪了，但总算把馅都包进去了。",
        "next": "s5_intro",
    },
    "s4_miss": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "苦笑",
        "text": "两个包子的褶没捏紧，馅露出来了……露馅的包子。先蒸了再说。",
        "next": "s5_intro",
    },

    # ========== 第五步：蒸制 ==========
    "s5_intro": {
        "bg": "food_craft",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "期待",
        "text": "第五步，蒸制。摆笼、盖盖、点火。外公写「火候是包子的最后一道手艺，急不得」。",
        "next": "s5_qa",
    },
    "s5_qa": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "嵊州文化问答⑤：嵊州竹编这样的非遗技艺，通常是怎样传承的？",
        "feedback": "正确答案：家族世代相传。竹编等手艺常在师徒与家人之间靠长期实践传下去，正像外公想把手艺交给小满。",
        "choices": [
            {
                "text": "家族世代相传",
                "next": "s5_game",
                "effects": {"city_taste": 1, "flag_add": "文化通·五"},
                "primary": True,
            },
            {
                "text": "学校统一教授",
                "next": "s5_game",
            },
            {
                "text": "工厂批量培训",
                "next": "s5_game",
            },
        ],
    },
    "s5_game": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "控制火候和蒸汽，在最佳时机揭开蒸笼盖。火候是包子的最后一道手艺。",
        "action": {
            "type": "minigame",
            "id": "chen_order",
            "gameplay": "cooking_step",
            "game_config": {
                "step": "steam",
                "instruction": "控制火候，在蒸汽进入金色区间时开笼。",
            },
            "routes": {
                "perfect": {"next": "s5_good", "effects": {"craft": 2, "reputation": 1, "steam": 1}},
                "pass": {"next": "s5_ok", "effects": {"craft": 1, "steam": 1}},
                "miss": {"next": "s5_miss", "effects": {"steam": 1}},
            },
        },
    },
    "s5_good": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "蒸笼打开，白气弥漫，一笼包子出现了。褶子微微张开，像刚从梦里醒来。",
        "next": "t001",
    },
    "s5_ok": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "蒸笼打开，白气散去。包子热气腾腾，虽然形状不太规整。",
        "next": "t001",
    },
    "s5_miss": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "蒸笼打开，有一两个包子塌了。白气升起来，像是叹了口气。",
        "next": "t001",
    },

    # ========== 出笼·品尝 ==========
    "t001": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "品尝",
        "text": "……好像没有外公做的好吃。",
        "next": "t002",
    },
    "t002": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "低头",
        "text": "老面，到底差在哪里呢？",
        "next": "t003",
    },
    "t003": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "林小满收拾案板时，发现柜门夹层里卡着一张折过几次的油纸。边角沾着一点面粉，像是被人反复拿起又放下。",
        "next": "t004",
    },
    "t004": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "纸上是外公的字：「阿满不爱吃葱段，切细些。考试那晚她说不饿，还是留两个，放笼里温着。醋嫌酸，她那碟里点一点糖。」背面还有一行：「这不算店里的配方。她长大了想换口味，就让她自己调。」",
        "next": "t005",
    },
    "t005": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "思索",
        "text": "这几行字不能告诉我老面该发多久，却把外公记得的我留在了纸上……我想找回的，也许不只是那个味道。",
        "next": "t006",
    },
    "t006": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "思索",
        "text": "这张便签要怎么收好？",
        "context": "按自己的心意收好，两个选择都会继续故事。",
        "choices": [
            {
                "text": "抄到食谱边上，免得以后忘了。",
                "next": "t006a",
            },
            {
                "text": "折好放进围裙口袋。",
                "next": "t006b",
            },
        ],
    },
    "t006a": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "林小满把几行字认真抄在食谱边上。她仍想先照着外公的做法试一遍。",
        "next": "t007",
    },
    "t006b": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "林小满把油纸折好收进围裙口袋，指尖在「她那碟」三个字上停了一会儿。",
        "next": "t007",
    },
    "t007": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "她还说不清这张便签意味着什么，只知道自己仍想先做出一笼像外公的包子。",
        "next": "q_grade",
    },

    # ========== 评分 ==========
    "q_grade": {
        "bg": "shop_interior",
        "speaker": "系统",
        "portrait": "",
        "text": "第一笼包子完成，五步制作与文化问答的综合评价。",
        "action": {
            "type": "grade_check",
            "rules": [
                {
                    "when": "craft >= 6 and city_taste >= 3",
                    "next": "q_high1",
                    "effects": {"chapter1_grade": "high", "bond_qiu": 1},
                },
                {
                    "when": "craft >= 3 or city_taste >= 1",
                    "next": "q_mid1",
                    "effects": {"chapter1_grade": "mid"},
                },
            ],
            "fallback": {
                "next": "q_low1",
                "effects": {"chapter1_grade": "low"},
            },
        },
    },
    "q_high1": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "虽然比不上外公的手艺，但这一笼包子有模有样，每一个褶子都是认真的痕迹。",
        "next": "z001",
    },
    "q_mid1": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "第一笼包子做完了。味道差了些，但至少把外公的食谱走了一遍。",
        "next": "z001",
    },
    "q_low1": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "第一笼包子做坏了几个，但外公说过——做坏的那只最会教人。",
        "next": "z001",
    },

    # ========== 张思铭登场 ==========
    "z001": {
        "bg": "shop_exterior",
        "speaker": "旁白",
        "portrait": "",
        "text": "蒸笼放下后，门口传来敲门声。一个年轻男人推门进来，背着双肩包，工牌挂在脖子上。",
        "next": "z002",
    },
    "z002": {
        "bg": "shop_interior",
        "speaker": "张思铭",
        "portrait": "张思铭",
        "emotion": "进门",
        "text": "早上好，听说这家店今天重新开门……",
        "next": "z003",
    },
    "z003": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "他看到林小满，又看到桌上的包子，愣了一下。",
        "next": "z004",
    },
    "z004": {
        "bg": "shop_interior",
        "speaker": "张思铭",
        "portrait": "张思铭",
        "emotion": "意外",
        "text": "小满？",
        "next": "z005",
    },
    "z005": {
        "bg": "shop_interior",
        "speaker": "林小满",
        "portrait": "小满",
        "emotion": "疑惑",
        "text": "你怎么认识我？",
        "next": "z006",
    },
    "z006": {
        "bg": "shop_interior",
        "speaker": "张思铭",
        "portrait": "张思铭",
        "emotion": "解释",
        "text": "我是张思铭，在外地调来嵊州分公司上班。你外公在的时候，我天天早上来买包子。",
        "next": "z007",
    },
    "z007": {
        "bg": "shop_interior",
        "speaker": "张思铭",
        "portrait": "张思铭",
        "emotion": "请求",
        "text": "我能尝一个吗？",
        "next": "z008",
    },
    "z008": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "",
        "text": "林小满点头。张思铭拿起一个包子，咬了一口。停顿片刻。张思铭的表情慢慢凝重下来。",
        "next": "z009",
    },
    "z009": {
        "bg": "shop_interior",
        "speaker": "张思铭",
        "portrait": "张思铭",
        "emotion": "凝重",
        "text": "小满，这不是林叔的包子吧？",
        "next": "q010",
    },
    "q010": {
        "bg": "shop_interior",
        "speaker": "旁白",
        "portrait": "小满",
        "emotion": "侧影",
        "text": "画面定格。窗外，青瓦白墙的老街在晨光里沉默。",
        "next": "q018",
    },

    # ========== 章末 ==========
    "q018": {
        "bg": "street",
        "speaker": "系统",
        "portrait": "小满",
        "emotion": "独自",
        "text": "第一章完成：获得「失传老面配方·残页一」，城味 +1。「这不是林叔的包子。」张思铭这句话扎了一根刺。明天清晨，店门还要开——外公那时候，也遇到过没人来的早晨吗？",
        "action": {
            "type": "ending",
            "id": "chapter_1_complete",
            "effects": {
                "city_taste": 1,
                "recipe_page_1": True,
                "route_qiu": True,
                "location_chongren": True,
            },
        },
    },
}
