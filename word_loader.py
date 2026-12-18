from pathlib import Path

def load_words(length):

    if length not in range(5, 11):
        raise ValueError("Word length must be between 5 and 10.")

    data_folder = Path(__file__).resolve().parent / "data"
    file_path = data_folder / f"words_{length}.txt"

    with open(file_path, "r", encoding="utf-8") as file:
        words = file.read().splitlines()

    return words


if __name__ == "__main__":
    words = load_words(5)

    print("Total words:", len(words))
    print("First 10 words:", words[:10])