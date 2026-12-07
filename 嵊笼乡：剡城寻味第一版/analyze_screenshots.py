import os
import sys
from PIL import Image, ImageStat

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = []
def P(m): print(m, flush=True); OUT.append(m)

def load_latest(prefix):
    cands = [f for f in os.listdir(BASE_DIR) if f.startswith(prefix) and f.endswith('.png')]
    if not cands: return None
    cands.sort(key=lambda f: os.path.getmtime(os.path.join(BASE_DIR, f)), reverse=True)
    p = os.path.join(BASE_DIR, cands[0])
    img = Image.open(p).convert('RGB')
    P('[LOAD] ' + cands[0] + ' ' + str(img.size))
    return img, p

def img_stats(img):
    stat = ImageStat.Stat(img)
    return {'mean': [round(x,1) for x in stat.mean], 'std': [round(x,1) for x in stat.stddev]}

def diff_ratio(imgA, imgB):
    if imgA.size != imgB.size:
        imgB = imgB.resize(imgA.size)
    pa = imgA.load(); pb = imgB.load()
    w,h = imgA.size
    diff = 0; total = w*h
    # 采样加速：每 5x5 采1像素
    sampled = 0
    for y in range(0, h, 5):
        for x in range(0, w, 5):
            ra,ga,ba = pa[x,y]
            rb,gb,bb = pb[x,y]
            if abs(ra-rb)>15 or abs(ga-gb)>15 or abs(ba-bb)>15:
                diff += 1
            sampled += 1
    return diff / sampled if sampled > 0 else 0

def count_color(img, bbox, predicate):
    crop = img.crop(bbox)
    px = crop.load()
    w,h = crop.size
    c = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r,g,b = px[x,y]
            if predicate(r,g,b):
                c += 1
    total = (w//2)*(h//2) if w>1 and h>1 else 1
    return c, total, c/total

def region_diversity(img, bbox):
    # 衡量区域内像素多样性（高=有很多UI元素）
    crop = img.crop(bbox)
    stat = ImageStat.Stat(crop)
    return sum(stat.stddev) / 3

def find_ui_clusters(img, bbox, min_pixels=20):
    # 找深色/浅色对比 UI 块：简单做法，统计边缘数量
    crop = img.crop(bbox)
    px = crop.load()
    w,h = crop.size
    edges = 0
    for y in range(h-1):
        for x in range(w-1):
            r1,g1,b1 = px[x,y]
            r2,g2,b2 = px[x+1,y]
            d = abs(r1-r2)+abs(g1-g2)+abs(b1-b2)
            if d > 80: edges += 1
    density = edges / (w*h) if w*h>0 else 0
    return edges, density

def main():
    P('====== SCREENSHOT ANALYSIS REPORT ======')
    
    s1 = load_latest('step1_mainmenu')
    s3 = load_latest('step3_story_hud')
    s6 = load_latest('step6_dialog')
    s8 = load_latest('step8_answer')
    
    if not s1 or not s3 or not s6 or not s8:
        P('[FATAL] Missing screenshots!')
        return
    img1, p1 = s1; img3, p3 = s3; img6, p6 = s6; img8, p8 = s8
    W, H = img1.size
    P('Screen size: ' + str((W,H)))
    
    # === MILESTONE 1: 主菜单存在 ===
    P('')
    P('### [M1] 步骤1：主菜单画面确认 ###')
    st1 = img_stats(img1)
    P('  全屏亮度均值=' + str(st1['mean']) + ' std=' + str(st1['std']))
    # 查找红色高亮按钮像素 (R>200, G<130, B<130)
    red_btn = count_color(img1, (0,0,W,H), lambda r,g,b: r>200 and g<130 and b<130 and r-g>90 and r-b>90)
    P('  红色按钮像素(高亮红): ' + str(red_btn[0]) + '/' + str(red_btn[1]) + ' = ' + str(round(red_btn[2]*100,3)) + '%')
    # 列出红色像素集中的区域（扫描窗口横向切片找红色浓度）
    px1 = img1.load()
    row_red = [0]*H
    col_red = [0]*W
    for y in range(0,H,3):
        for x in range(0,W,3):
            r,g,b = px1[x,y]
            if r>200 and g<130 and b<130 and r-g>90 and r-b>90:
                row_red[y]+=1; col_red[x]+=1
    max_row = max(range(H), key=lambda i: row_red[i])
    max_col = max(range(W), key=lambda i: col_red[i])
    P('  红色像素最强行 y=' + str(max_row) + ' (count=' + str(row_red[max_row]) + ') 最强列 x=' + str(max_col) + ' (count=' + str(col_red[max_col]) + ')')
    P('  => 红色高亮按钮中心约在 (' + str(max_col) + ',' + str(max_row) + ')')
    # 判断在屏幕哪个水平位置
    rel_x = max_col / W
    if rel_x < 0.35: pos_txt='左侧(可能有问题，主按钮通常在中心)'
    elif rel_x < 0.65: pos_txt='水平中部(正常)'
    else: pos_txt='右侧' 
    P('  水平位置 ' + str(round(rel_x*100,1)) + '% - ' + pos_txt)
    rel_y = max_row / H
    P('  垂直位置 ' + str(round(rel_y*100,1)) + '%')
    actual_click = (292,487)
    # 实际点击位置与最强红色像素距离
    dist = ((actual_click[0]-max_col)**2 + (actual_click[1]-max_row)**2) ** 0.5
    P('  脚本点击位置 ' + str(actual_click) + ' 距离真实按钮中心距离 = ' + str(int(dist)) + ' 像素')
    if dist < 200: P('  => PASS: 点击位置接近真实红色按钮')
    else: P('  => WARNING: 点击位置偏离红色高亮区域较大！可能点错了')
    
    # === MILESTONE 2: 进入剧情（主菜单->剧情场景画面变化） ===
    P('')
    P('### [M2] 步骤2-3：点击后是否进入剧情场景 ###')
    d13 = diff_ratio(img1, img3)
    P('  step1 vs step3 画面差异度(采样): ' + str(round(d13*100, 2)) + '%')
    if d13 > 0.15: P('  => PASS: 点击后画面发生显著变化，疑似进入剧情场景')
    elif d13 > 0.05: P('  => 部分变化，可能进入过场或仍在加载')
    else: P('  => FAIL: 画面几乎没变化！可能没点中开始剧情按钮或卡住')
    
    # === MILESTONE 3: HUD 顶部栏和右上角按钮组 ===
    P('')
    P('### [M3] 步骤3：HUD顶部栏 + 右上角按钮组 ###')
    hud_rect = (0, 0, W, int(H*0.13))
    topright_rect = (int(W*0.70), 0, W, int(H*0.13))
    # 比较主菜单和剧情的HUD区域
    hud1_div = region_diversity(img1, hud_rect)
    hud3_div = region_diversity(img3, hud_rect)
    P('  HUD区域(顶部13%)像素色彩标准差均值: 主菜单=' + str(round(hud1_div,1)) + '  剧情=' + str(round(hud3_div,1)))
    # 右上角按钮区域 边缘密度（按钮应该有大量高对比边缘）
    tr1_edges, tr1_dens = find_ui_clusters(img1, topright_rect)
    tr3_edges, tr3_dens = find_ui_clusters(img3, topright_rect)
    P('  右上角按钮区边缘密度: 主菜单 edges=' + str(tr1_edges) + ' dens=' + str(round(tr1_dens*1000,2)) + 'o/oo')
    P('                            剧情 edges=' + str(tr3_edges) + ' dens=' + str(round(tr3_dens*1000,2)) + 'o/oo')
    if tr3_dens > 0.010: P('  => PASS: 右上角按钮区存在密集UI边缘，可能有 笼宝/主页/存档/... 按钮组')
    else: P('  => 待确认: 右上角按钮区边缘不突出')
    # 文字特征：顶部栏是否有深色像素（文字）
    dark_text = count_color(img3, hud_rect, lambda r,g,b: r<90 and g<90 and b<90)
    light_text = count_color(img3, hud_rect, lambda r,g,b: r>220 and g>220 and b>220)
    P('  HUD中深色像素(可能文字): ' + str(round(dark_text[2]*100,1)) + '%  浅色像素(文字/蒸汽条): ' + str(round(light_text[2]*100,1)) + '%')
    
    # === MILESTONE 4: 右下角笼宝立绘 ===
    P('')
    P('### [M4] 步骤4：右下角笼宝小笼包精灵立绘 ###')
    pet_rect = (int(W*0.78), int(H*0.75), W, H)
    # 小笼包特征：米白肤色/暖色高亮 + 深色眼睛边框
    warm = count_color(img3, pet_rect, lambda r,g,b: r>200 and g>180 and b>120 and r>g)
    dark_edge = count_color(img3, pet_rect, lambda r,g,b: r<80 and g<60 and b<50)
    # 背景对比：整个屏幕右下角同面积的普通区域应该颜色单一
    left_same_area = (int(W*0.05), int(H*0.75), int(W*0.27), H)
    left_dark = count_color(img3, left_same_area, lambda r,g,b: r<80 and g<60 and b<50)
    P('  右下角区域 暖色肤色像素: ' + str(round(warm[2]*100,1)) + '%')
    P('  右下角区域 深色轮廓像素: ' + str(round(dark_edge[2]*100,1)) + '%')
    P('  左下角同面积 深色像素对比: ' + str(round(left_dark[2]*100,1)) + '% (对照背景基准)')
    if dark_edge[2] > left_dark[2] * 1.5 and warm[2] > 0.01: P('  => PASS: 右下角区域有显著的暖色和深色像素，符合立绘特征')
    else: P('  => 待确认: 右下角特征不明显')
    
    # === MILESTONE 5-6: Q键后对话框弹出 ===
    P('')
    P('### [M5-6] 步骤5-6：按Q键后笼宝对话框 ###')
    # 整体变暗检查（半透明遮罩）
    st3 = img_stats(img3); st6 = img_stats(img6)
    bright3 = sum(st3['mean'])/3; bright6 = sum(st6['mean'])/3
    P('  全屏平均亮度: 剧情=' + str(round(bright3,1)) + '  按Q后=' + str(round(bright6,1)))
    darken = (bright3 - bright6) / bright3 if bright3>0 else 0
    P('  变暗比例: ' + str(round(darken*100,1)) + '%')
    if darken > 0.05: P('  => PASS: 屏幕明显变暗，符合半透明遮罩特征')
    else: P('  => 未变暗: 可能对话框没弹出 或 遮罩不透明度过低')
    
    # 中心区域变化（对话框出现）
    center_rect = (int(W*0.15), int(H*0.15), int(W*0.85), int(H*0.85))
    d36_center = diff_ratio(img3.crop(center_rect), img6.crop(center_rect))
    P('  中心区域(70%x70%) step3 vs step6 差异: ' + str(round(d36_center*100,1)) + '%')
    if d36_center > 0.08 or darken > 0.05: P('  => PASS: 中心区域有UI变化/变暗，疑似弹出笼宝对话框')
    else: P('  => FAIL: 按Q后没有明显对话框视觉证据')
    
    # === MILESTONE 7-8: 输入问题 + API回答 ===
    P('')
    P('### [M7-8] 步骤7-8：输入问题 + API回答 ###')
    d68_center = diff_ratio(img6.crop(center_rect), img8.crop(center_rect))
    P('  中心区域 step6(输入后) vs step8(回答后) 差异: ' + str(round(d68_center*100,1)) + '%')
    # 中心区域深色像素（文字）数量变化
    dark6 = count_color(img6, center_rect, lambda r,g,b: r<70 and g<70 and b<70)
    dark8 = count_color(img8, center_rect, lambda r,g,b: r<70 and g<70 and b<70)
    P('  中心深色像素(文字): step6=' + str(round(dark6[2]*100,2)) + '%  step8=' + str(round(dark8[2]*100,2)) + '%')
    if dark8[2] > dark6[2] * 1.15: P('  => PASS: step8深色(文字)像素显著增加，API可能返回了回答')
    elif d68_center > 0.03: P('  => 部分变化: 中心区域有一定变化，但文字增加不明显')
    else: P('  => FAIL: 中心几乎无变化，API可能无返回 或 输入/发送未成功 或 报错')
    
    # 检查错误弹窗扫描（在测试日志里）
    P('')
    P('### [ERROR CHECK] 错误弹窗 ###')
    err_pngs = [f for f in os.listdir(BASE_DIR) if 'error' in f.lower() and f.endswith('.png')]
    if err_pngs: P('  => FAIL: 发现错误弹窗截图: ' + str(err_pngs))
    else: P('  => PASS: 未发现错误弹窗截图')
    
    P('')
    P('====== ANALYSIS END ======')

if __name__=='__main__': main()