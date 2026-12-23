#agents/frequency_agent.py

#Name: Jevaguhn Johnson
#Course ID#: COMP3220
#Final Group Project

from agent_template import WordleAgent

def get_letter_frequency(words):
    frequency_of_letter = {}
    for word in words:#creates a dictionary where the key is the lettter and the value is the frequency of the letter in the words list
        for letter in set(word.lower()):#set is used to only count for unique letters in a given word
            if letter in frequency_of_letter:
                frequency_of_letter[letter] += 1
            else:
                frequency_of_letter[letter]= 1
    return frequency_of_letter

def word_heuristic_score(words):
    frequency_of_letter = get_letter_frequency(words)
    word_scores = {}
    for word in words:#assigns each word a heurestic score, which is calculated by summing the frequency of its unique letters
        score =0
        for letters in set(word.lower()):
            score += frequency_of_letter[letters]
        word_scores[word] = score 
    return word_scores


def select_word(words):#chooses word based on how frequent its letters are
    if not words:
        raise ValueError("No candidates remaining")
    word_scores = word_heuristic_score(words)
    return max(sorted(word_scores), key=word_scores.get)


class FrequencyAgent(WordleAgent):#class initialisation
    def choose_guess(self, candidates, history):
        return select_word(candidates)
