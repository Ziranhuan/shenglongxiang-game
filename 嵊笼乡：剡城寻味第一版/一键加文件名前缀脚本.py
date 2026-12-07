import os

def add_prefix_to_files():
    folder_path = input("请输入文件夹路径：").strip()
    prefix = input("请输入要添加的前缀文字：").strip()

    if not os.path.isdir(folder_path):
        print("路径不存在，请检查后重试！")
        return

    files = os.listdir(folder_path)
    if not files:
        print("文件夹为空，没有文件可以处理。")
        return

    count = 0
    for filename in files:
        old_path = os.path.join(folder_path, filename)
        # 只处理文件，跳过子文件夹
        if os.path.isfile(old_path):
            new_filename = prefix + filename
            new_path = os.path.join(folder_path, new_filename)
            os.rename(old_path, new_path)
            print(f"已重命名：{filename} -> {new_filename}")
            count += 1

    print(f"\n完成！共处理 {count} 个文件。")

if __name__ == "__main__":
    add_prefix_to_files()