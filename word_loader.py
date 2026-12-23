#word_loader.py
from pathlib import Path

def load_words(length: int) -> list[str]:

    if length not in range(5, 11):
        raise ValueError("Word length must be between 5 and 10.")

    data_folder = Path(__file__).resolve().parent / "data"
    file_path = data_folder / f"words_{length}.txt"

    with open(file_path, "r", encoding="utf-8") as file:
        words = file.read().splitlines()

    return words

def load_answers(length: int) -> list[str]:

    if length not in range(5, 11):
        raise ValueError("Word length must be between 5 and 10.")

    data_folder = Path(__file__).resolve().parent / "data"
    file_path = data_folder / f"answers_{length}.txt"

    with open(file_path, "r", encoding="utf-8") as file:
        answers = file.read().splitlines()

    return answers


if __name__ == "__main__":
     for length in range(5, 11):
        words = load_words(length)
        answers = load_answers(length)

        print(f"{length}-letter valid guess words: {len(words)}")
        print(f"{length}-letter possible secret words: {len(answers)}")
        print()
