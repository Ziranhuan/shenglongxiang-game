"""嵊笼乡：剡城寻味 · 启动入口。"""

from pathlib import Path

from engine import run_game


if __name__ == "__main__":
    run_game(Path(__file__).resolve().parent)


