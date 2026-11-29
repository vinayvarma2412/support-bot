import argparse
from pathlib import Path

from model_config import PROJECT_FOLDER


def main():
    parser = argparse.ArgumentParser(description="Read a knowledge article.")
    parser.add_argument("article", type=Path, nargs="?",
                        default=PROJECT_FOLDER / "examples" / "board-game-cafe" / "knowledge" / "reservations.md")
    args = parser.parse_args()
    try:
        print(args.article.read_text(encoding="utf-8"), end="")
    except OSError as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
