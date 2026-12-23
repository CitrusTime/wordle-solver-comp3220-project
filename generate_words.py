#generate_words.py

from wordfreq import top_n_list, zipf_frequency
from nltk.corpus import wordnet
from pathlib import Path
from better_profanity import profanity

# Obtain English dictionary words from WordNet
dictionary_words = set()

for synset in wordnet.all_synsets():
    for lemma in synset.lemmas():
        word = lemma.name()

        if word.islower() and word.isascii() and word.isalpha():
            dictionary_words.add(word)

# Obtain frequently used English words
words = top_n_list("en", 100000)

# Locate the data folder
data_folder = Path(__file__).resolve().parent / "data"
data_folder.mkdir(exist_ok=True)

# Generate word lists for lengths 5 to 10
for length in range(5, 11):

    # Allowed words
    valid_words = sorted({
        word for word in words
        if len(word) == length
        and word in dictionary_words
        and not profanity.contains_profanity(word)
    })

    file_path = data_folder / f"words_{length}.txt"

    with open(file_path, "w", encoding="utf-8") as file:
        file.write("\n".join(valid_words))

    # Possible secret words
    answers = [
        word for word in valid_words
        if zipf_frequency(word, "en") >= 4.0
    ]

    answer_file_path = data_folder / f"answers_{length}.txt"

    with open(answer_file_path, "w", encoding="utf-8") as file:
        file.write("\n".join(answers))

    print(f"{length}-letter valid guess words: {len(valid_words)}")
    print(f"{length}-letter possible secret words: {len(answers)}")
