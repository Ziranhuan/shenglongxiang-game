import tkinter as tk
from PIL import Image, ImageDraw, ImageTk

# 创建根窗口
root = tk.Tk()
root.title("暖黄光晕")
root.geometry("800x600")
root.configure(bg="#1a1a2e")  # 深色背景衬托光晕

# 1. 生成一个暖黄径向渐变的圆形图片（直径 80px，可调）
def create_glow_image(size=80):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # 从中心向外绘制渐变（颜色从暖黄到透明）
    for r in range(size//2, 0, -1):
        alpha = int(255 * (1 - r/(size//2)))  # 越靠外越透明
        # 颜色：中心更亮，边缘暖黄
        if r > size//4:
            color = (255, 200, 100, alpha // 2)  # 外层淡黄
        else:
            color = (255, 230, 180, alpha)       # 内层亮白黄
        draw.ellipse((size//2-r, size//2-r, size//2+r, size//2+r),
                     fill=color, outline=None)
    return ImageTk.PhotoImage(img)

glow_img = create_glow_image(80)  # 大小 80px

# 2. 创建一个 Canvas 覆盖全窗口（透明背景）
canvas = tk.Canvas(root, width=800, height=600, highlightthickness=0, bg='#1a1a2e')
canvas.pack(fill=tk.BOTH, expand=True)

# 在 Canvas 上创建光晕图片对象（初始位置左上角）
glow_id = canvas.create_image(0, 0, image=glow_img, anchor='center')

# 3. 鼠标移动事件：更新光晕位置
def on_mouse_move(event):
    canvas.coords(glow_id, event.x, event.y)

canvas.bind('<Motion>', on_mouse_move)

# 4. 鼠标离开窗口时隐藏光晕
def on_leave(event):
    canvas.itemconfig(glow_id, state='hidden')

def on_enter(event):
    canvas.itemconfig(glow_id, state='normal')

canvas.bind('<Leave>', on_leave)
canvas.bind('<Enter>', on_enter)

# 5. 添加一些游戏内容示例（放在 Canvas 上）
canvas.create_text(400, 150, text="🏮 暖光古堡", font=('Arial Black', 40), fill='#ffdd99')
canvas.create_text(400, 220, text="—— 提灯探索未知 ——", font=('Arial', 16), fill='#cccccc')
btn = tk.Button(root, text="推开大门", font=('Arial', 20),
                bg='#ffaa55', fg='#1a1a2e', relief='flat')
canvas.create_window(400, 350, window=btn)

root.mainloop()
