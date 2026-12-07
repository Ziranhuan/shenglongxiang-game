import time
import os
import sys
import pyautogui
import pygetwindow as gw
from PIL import ImageGrab, Image

pyautogui.FAILSAFE = True

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG = []

def log(msg):
    print(msg, flush=True)
    LOG.append(msg)

def save_log():
    with open(os.path.join(BASE_DIR, 'test_log.txt'), 'w', encoding='utf-8') as f:
        f.write(chr(10).join(LOG))

def screenshot(name, region=None):
    ts = time.strftime('%H%M%S')
    path = os.path.join(BASE_DIR, name + '_' + ts + '.png')
    if region:
        img = ImageGrab.grab(bbox=region)
    else:
        img = ImageGrab.grab()
    img.save(path)
    log('[SCREENSHOT] ' + name + ' saved: ' + path + ' size=' + str(img.size))
    return path, img

def find_window():
    wins = gw.getWindowsWithTitle('嵊笼乡')
    if not wins:
        wins = gw.getWindowsWithTitle('剡城寻味')
    if not wins:
        return None
    w = wins[0]
    log('[WINDOW] Found: title=' + str(w.title) + ' pos=' + str((w.left,w.top)) + ' size=' + str((w.width,w.height)))
    return w

def activate_window(w):
    try:
        if w.isMinimized:
            w.restore()
        w.activate()
        time.sleep(0.5)
        return True
    except Exception as e:
        log('[WINDOW] Activate failed: ' + str(e))
        return False

def find_red_button(img, win_rect):
    wl, wt, ww, wh = win_rect
    crop = img.crop((wl, wt, wl+ww, wt+wh))
    pixels = crop.load()
    w, h = crop.size
    red_pixels = []
    for y in range(h):
        for x in range(w):
            r, g, b = pixels[x, y][:3]
            if r > 180 and g < 120 and b < 120 and r - g > 80 and r - b > 80:
                red_pixels.append((x, y))
    if not red_pixels:
        log('[BUTTON] No red pixels found')
        return None
    avg_x = sum(p[0] for p in red_pixels) / len(red_pixels)
    avg_y = sum(p[1] for p in red_pixels) / len(red_pixels)
    log('[BUTTON] Found ' + str(len(red_pixels)) + ' red pixels, center in window: (' + str(int(avg_x)) + ',' + str(int(avg_y)) + ')')
    screen_x = wl + int(avg_x)
    screen_y = wt + int(avg_y)
    return (screen_x, screen_y)

def main():
    log('=' * 50)
    log('TEST START ' + time.strftime('%Y-%m-%d %H:%M:%S'))
    log('=' * 50)
    log('--- STEP 1: 主菜单截屏 ---')
    w = find_window()
    if not w:
        log('[FATAL] Cannot find game window!')
        save_log()
        return
    activate_window(w)
    win_rect = (w.left, w.top, w.width, w.height)
    path1, img1 = screenshot('step1_mainmenu')
    log('--- STEP 2: 点击开始剧情 ---')
    btn_pos = find_red_button(img1, win_rect)
    if btn_pos is None:
        cx = w.left + w.width // 2
        cy = w.top + int(w.height * 0.62)
        btn_pos = (cx, cy)
        log('[BUTTON] Use fallback: ' + str(btn_pos))
    log('[CLICK] Move and click: ' + str(btn_pos))
    pyautogui.moveTo(btn_pos[0], btn_pos[1], duration=0.3)
    time.sleep(0.2)
    pyautogui.click()
    log('[CLICK] Done')
    log('--- STEP 3: 等待3秒剧情场景 ---')
    time.sleep(3)
    try:
        err_wins = gw.getWindowsWithTitle('错误') + gw.getWindowsWithTitle('Error') + gw.getWindowsWithTitle('traceback')
        for ew in err_wins:
            if ew.visible and ew.width > 50:
                log('[ERROR] Popup: ' + str(ew.title) + ' ' + str(ew.width) + 'x' + str(ew.height))
    except Exception:
        pass
    path3, img3 = screenshot('step3_story_hud')
    wl, wt, ww, wh = win_rect
    hud_bbox = (wl, wt, wl + ww, wt + int(wh * 0.13))
    hud_crop = img3.crop(hud_bbox)
    hud_path = os.path.join(BASE_DIR, 'step3_hud_' + time.strftime('%H%M%S') + '.png')
    hud_crop.save(hud_path)
    log('[HUD] Top bar saved: ' + hud_path)
    btn_group_bbox = (wl + int(ww * 0.7), wt, wl + ww, wt + int(wh * 0.13))
    btn_crop = img3.crop(btn_group_bbox)
    btn_path = os.path.join(BASE_DIR, 'step3_topright_' + time.strftime('%H%M%S') + '.png')
    btn_crop.save(btn_path)
    log('[HUD] Top-right buttons saved: ' + btn_path)
    log('--- STEP 4: 右下角笼宝立绘 ---')
    pet_bbox = (wl + int(ww * 0.78), wt + int(wh * 0.75), wl + ww, wt + wh)
    pet_crop = img3.crop(pet_bbox)
    pet_path = os.path.join(BASE_DIR, 'step4_pet_' + time.strftime('%H%M%S') + '.png')
    pet_crop.save(pet_path)
    log('[PET] Pet region saved: ' + pet_path)
    pet_pixels = pet_crop.load()
    pw, ph = pet_crop.size
    light_count = 0
    for yy in range(ph):
        for xx in range(pw):
            r, g, b = pet_pixels[xx, yy][:3]
            if r > 200 and g > 180 and b > 120:
                light_count += 1
    pct = 100*light_count/(pw*ph) if pw*ph>0 else 0
    log('[PET] warm/light pixels: ' + str(light_count) + '/' + str(pw*ph) + ' (' + ('%.1f' % pct) + '%)')
    log('--- STEP 5: 按 Q 键 ---')
    activate_window(w)
    time.sleep(0.3)
    pyautogui.press('q')
    log('[KEY] pressed q')
    time.sleep(1)
    log('--- STEP 6: 截屏确认对话框 ---')
    path6, img6 = screenshot('step6_dialog')
    crop_center = img6.crop((wl + int(ww * 0.1), wt + int(wh * 0.1), wl + int(ww * 0.9), wt + int(wh * 0.9)))
    center_path = os.path.join(BASE_DIR, 'step6_center_' + time.strftime('%H%M%S') + '.png')
    crop_center.save(center_path)
    log('[DIALOG] Center region saved: ' + center_path)
    log('--- STEP 7: 输入问题并回车 ---')
    activate_window(w)
    input_x = wl + ww // 2
    input_y = wt + int(wh * 0.78)
    log('[INPUT] Click input: ' + str((input_x, input_y)))
    pyautogui.click(input_x, input_y)
    time.sleep(0.3)
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(0.1)
    question = '嵊州小笼包怎么做'
    try:
        import pyperclip
        pyperclip.copy(question)
        time.sleep(0.2)
        pyautogui.hotkey('ctrl', 'v')
        log('[INPUT] Pasted: ' + question)
    except Exception as e:
        log('[INPUT] pyperclip fail: ' + str(e))
        try:
            pyautogui.typewrite(question, interval=0.1)
        except Exception as e2:
            log('[INPUT] typewrite fail: ' + str(e2))
    time.sleep(0.3)
    log('[INPUT] Press Enter')
    pyautogui.press('enter')
    log('--- STEP 8: 等待5秒看回答 ---')
    time.sleep(5)
    path8, img8 = screenshot('step8_answer')
    try:
        all_wins = gw.getAllWindows()
        for aw in all_wins:
            if aw.visible and aw.width > 200 and aw.height > 100:
                title = (aw.title or '').strip()
                if any(k in title for k in ['错误', 'Error', 'Traceback', 'Exception', 'Python']):
                    log('[ERROR_WIN] ' + str(title) + ' ' + str(aw.width) + 'x' + str(aw.height))
                    try:
                        err_bbox = (aw.left, aw.top, aw.left + aw.width, aw.top + aw.height)
                        err_img = ImageGrab.grab(bbox=err_bbox)
                        err_path = os.path.join(BASE_DIR, 'error_popup_' + time.strftime('%H%M%S') + '.png')
                        err_img.save(err_path)
                        log('[ERROR_WIN] Screenshot: ' + err_path)
                    except Exception as ee:
                        log('[ERROR_WIN] screenshot fail: ' + str(ee))
    except Exception as e:
        log('[ERROR_SCAN] scan error: ' + str(e))
    save_log()
    log('=' * 50)
    log('TEST END ' + time.strftime('%Y-%m-%d %H:%M:%S'))
    log('=' * 50)
    log('=== Screenshots ===')
    for name in sorted(os.listdir(BASE_DIR)):
        if name.endswith('.png'):
            fp = os.path.join(BASE_DIR, name)
            mtime = time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(fp)))
            log('  ' + mtime + '  ' + name)
    save_log()
if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        import traceback
        log('[FATAL] ' + traceback.format_exc())
        save_log()
        sys.exit(1)