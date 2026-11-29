import argparse
import json
from pathlib import Path

from model_config import PROJECT_FOLDER, ask_model
from support_bot import answer_question


def main():
    parser = argparse.ArgumentParser(description="Answer a question using project knowledge.")
    parser.add_argument("question", help="A user question, in quotes")
    parser.add_argument("--knowledge", type=Path,
                        default=PROJECT_FOLDER / "examples" / "board-game-cafe" / "knowledge")
    args = parser.parse_args()

    try:
        result = answer_question(args.question, args.knowledge, ask_model)
    except (OSError, RuntimeError) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
