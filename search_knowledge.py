import argparse
from pathlib import Path

from support_bot import find_passage


def main():
    parser = argparse.ArgumentParser(description="Find a passage in a project's knowledge folder.")
    parser.add_argument("question", help="A user question, in quotes")
    default_folder = Path(__file__).resolve().parent / "knowledge"
    parser.add_argument("--knowledge", type=Path, default=default_folder)
    args = parser.parse_args()

    try:
        passage = find_passage(args.question, args.knowledge)
    except OSError as exc:
        parser.exit(1, f"{exc}\n")
    if passage is None:
        print("No matching passage found.")
    else:
        print(f"Matching passage from {passage.file}\n\n{passage.text}")


if __name__ == "__main__":
    main()
