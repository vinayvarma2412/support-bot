from pathlib import Path


def load_article() -> str:
    project_folder = Path(__file__).resolve().parent
    article_path = project_folder / "knowledge" / "tournament-rules.md"
    return article_path.read_text(encoding="utf-8")


def main():
    print(load_article(), end="")


if __name__ == "__main__":
    main()
