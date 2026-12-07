import os
import re

def rename_by_names():
    folder_path = input("请输入文件夹路径：").strip()
    text = input("请输入用顿号分隔的名称（如：aa、bb、cc）：").strip()

    if not os.path.isdir(folder_path):
        print("路径不存在，请检查后重试！")
        return

    # 按顿号分割，并去除空白
    names = [n.strip() for n in text.split("、") if n.strip()]
    if not names:
        print("没有识别到有效的名称！")
        return

    # 找出所有符合 crop_数字.扩展名 格式的文件
    pattern = re.compile(r"^crop_(\d+)(\.\w+)$", re.IGNORECASE)
    crop_files = []
    for filename in os.listdir(folder_path):
        match = pattern.match(filename)
        if match:
            num = int(match.group(1))
            ext = match.group(2)
            crop_files.append((num, filename, ext))

    if not crop_files:
        print("文件夹内没有找到 crop_数字.扩展名 格式的文件。")
        return

    # 按数字顺序排序（crop_1, crop_2, crop_3...）
    crop_files.sort(key=lambda x: x[0])

    if len(crop_files) != len(names):
        print(f"警告：文件数量（{len(crop_files)}）与名称数量（{len(names)}）不一致！")
        confirm = input("是否仍要继续（按较小数量匹配）？(y/n)：").strip().lower()
        if confirm != "y":
            print("已取消操作。")
            return

    count = 0
    for (num, old_filename, ext), new_name in zip(crop_files, names):
        old_path = os.path.join(folder_path, old_filename)
        new_filename = new_name + ext
        new_path = os.path.join(folder_path, new_filename)

        # 避免覆盖已存在的同名文件
        if os.path.exists(new_path):
            print(f"跳过：{new_filename} 已存在，未重命名 {old_filename}")
            continue

        os.rename(old_path, new_path)
        print(f"已重命名：{old_filename} -> {new_filename}")
        count += 1

    print(f"\n完成！共处理 {count} 个文件。")

if __name__ == "__main__":
    rename_by_names()