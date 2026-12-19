from wordfreq import top_n_list
from nltk.corpus import wordnet
from pathlib import Path

# Obtain English dictionary words from WordNet
dictionary_words = set()

for synset in wordnet.all_synsets():
    for lemma in synset.lemmas():
        word = lemma.name()

        if word.islower() and word.isascii() and word.isalpha():
            dictionary_words.add(word)

# Obtain frequently used English words
words = top_n_list("en", 50000)

# Locate the data folder
data_folder = Path(__file__).resolve().parent / "data"
data_folder.mkdir(exist_ok=True)

# Generate word lists for lengths 5 to 10
for length in range(5, 11):

    valid_words = sorted({
        word for word in words
        if len(word) == length
        and word in dictionary_words
    })

    file_path = data_folder / f"words_{length}.txt"

    with open(file_path, "w", encoding="utf-8") as file:
        file.write("\n".join(valid_words))

    print(f"{length}-letter words: {len(valid_words)}")