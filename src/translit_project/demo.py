"""Small command-line demo for the trained transliteration model."""

from __future__ import annotations

import argparse

from .model import MODEL_PATH, load_model, predict_one


def main() -> None:
    parser = argparse.ArgumentParser(description="Russian-to-English transliteration demo")
    parser.add_argument("text", nargs="*", help="Russian word or phrase to transliterate")
    args = parser.parse_args()

    model = load_model(MODEL_PATH)
    if args.text:
        text = " ".join(args.text)
        print(predict_one(model, text))
        return

    print("Russian-to-English transliteration demo. Type 'exit' to stop.")
    while True:
        text = input("Russian input: ").strip()
        if text.lower() in {"exit", "quit", "q"}:
            break
        print("Latin output:", predict_one(model, text))


if __name__ == "__main__":
    main()
