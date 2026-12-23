#agents/entropy_agent.py
#Name: Alonzo Brown, ID#: 620173600

from collections import Counter, defaultdict
import math
import statistics
from agent_template import WordleAgent, get_feedback
import numpy as np  # AI-assisted speed-up (Claude): vectorised feedback

"""
Used Sources:
1. Sanderson, Grant (3Blue1Brown). "Solving Wordle using information theory." 
    YouTube, Feb 6, 2022. https://www.youtube.com/watch?v=v68zYyaEmEA
    - Core Shannon entropy calculation for expected information gain.
    - Sigmoid probability weighting over word priors and expected-turns endgame heuristic.

2. Shannon, Claude E. "A Mathematical Theory of Communication." 
    Bell System Technical Journal, 1948.
    - Mathematical definition of information entropy: H(X) = -sum(P(x) * log2(P(x))).

3. Jurafsky, Daniel, and James H. Martin. "Speech and Language Processing" (Ch. 3: N-gram Language Models).
    - Character trigram Markov model with Laplace (add-one) smoothing used to estimate 
        intrinsic word probabilities without an external frequency corpus.

4. AI Assistance (Google Gemini):
    - Assisted with translating the character n-gram probability model and weighted 
        entropy scoring logic into Python code.
"""


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-50.0, min(50.0, x))))


def calculate_weighted_entropy(
    guess: str,
    candidate_probs: dict[str, float]
) -> float:
    if len(candidate_probs) <= 1:
        return 0.0

    pattern_probs = defaultdict(float)
    for candidate, prob in candidate_probs.items():
        pattern = get_feedback(guess, candidate)
        pattern_probs[pattern] += prob

    # Return calculated expected entropy: H(g) = - sum(P(p) * log_2(P(p)))
    return (
        -sum(
            p * math.log2(p)
            for p in pattern_probs.values()
            if p > 0
        )
    )


def encode(words: list[str]) -> np.ndarray:
    """Words -> (n_words, length) array of letter codes."""
    return np.array([[ord(ch) for ch in w] for w in words], dtype=np.int16)


def pattern_codes(guess: np.ndarray, secrets: np.ndarray) -> np.ndarray:
    """Feedback of one guess against every secret, each pattern as a base-3 number."""
    green = secrets == guess
    codes = np.zeros(len(secrets), dtype=np.int64)
    for i, letter in enumerate(guess):
        available = ((secrets == letter) & ~green).sum(axis=1)
        used = np.zeros(len(secrets), dtype=np.int64)
        for j in range(i):
            if guess[j] == letter:
                used += ~green[:, j]
        yellow = ~green[:, i] & (available > used)
        codes = codes * 3 + 2 * green[:, i] + yellow
    return codes


def entropy_of(codes: np.ndarray, probs: np.ndarray) -> float:
    p = np.bincount(codes, weights=probs)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def fast_entropy(guess: np.ndarray, secrets: np.ndarray, probs: np.ndarray) -> float:
    """
    Same result as calculate_weighted_entropy, for all candidates at once.
    AI Optimization by Claude
    """
    green = secrets == guess
    codes = np.zeros(len(secrets), dtype=np.int64)
    for i, letter in enumerate(guess):
        available = ((secrets == letter) & ~green).sum(axis=1)
        used = np.zeros(len(secrets), dtype=np.int64)
        for j in range(i):
            if guess[j] == letter:
                used += ~green[:, j]
        yellow = ~green[:, i] & (available > used)
        codes = codes * 3 + 2 * green[:, i] + yellow
    _, inverse = np.unique(codes, return_inverse=True)
    p = np.bincount(inverse, weights=probs)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def compute_ngram_priors(
    word_list: list[str],
    steepness: float = 0.80,
    percentile: float = 0.50
) -> dict[str, float]:
    """
    Estimate word commonness using 3-gram (trigram) character probabilities learned directly from word_list
    """
    if not word_list:
        return {}
    
    trigram_counts = Counter()
    bigram_counts = Counter()

    # Count character transitions across the entire dictionary
    for word in word_list:
        padded = f"^^{word}$"
        for i in range(len(padded) - 2):
            bigram_counts[padded[i:i+2]] += 1 # bigram = padded[i : i + 2]
            trigram_counts[padded[i:i+3]] += 1 # trigram = padded[i : i + 3]

    # Score each word using smoothed log-probabilities
    vocab_size = 27 # 26 letters + '$' end token
    raw_log_probs = {}
    for word in word_list:
        padded = f"^^{word}$"
        log_prob = 0.0
        for i in range(len(padded) - 2):
            bigram = padded[i : i + 2]
            trigram = padded[i : i + 3]
            # Laplace (+1) smoothing prevents zero-probability issues
            prob = (trigram_counts[trigram] + 1) / (bigram_counts[bigram] + vocab_size)
            log_prob += math.log(prob)
        
        raw_log_probs[word] = log_prob

    # Dynamically set the cutoff from the distribution (default: 50th percentile / median)
    sorted_scores = sorted(raw_log_probs.values())
    if percentile == 0.50:
        cutoff = statistics.median(sorted_scores)
    else:
        idx = min(len(sorted_scores) - 1, max(0, int(len(sorted_scores) * percentile)))
        cutoff = sorted_scores[idx]

    # Map raw log-probabilities to (0, 1) prior weights using the calibrated cutoff
    return {
        word: sigmoid(steepness * (score - cutoff))
        for word, score in raw_log_probs.items()
    }
    
class EntropyAgent(WordleAgent):
    _openers: dict = {}  # first guess per word list, shared by all instances
    _tables: dict = {}   # pattern table per word list, shared by all instances
    def __init__(
        self,
        valid_words: set[str],
        answers: list[str],
        length: int,
        steepness: float = 0.8, percentile: float = 0.5
    ):
        super().__init__(valid_words, answers, length)
        self.word_list = sorted(valid_words)  # fixed order: repeatable ties
        self.index = {w: i for i, w in enumerate(self.word_list)}
        words_key = tuple(self.word_list)
        if words_key not in self._tables:
            self._tables[words_key] = build_pattern_table(encode(self.word_list))
        self.table = self._tables[words_key]
        self.key = (tuple(self.word_list), tuple(sorted(answers)), steepness, percentile)
        self.priors = compute_ngram_priors(self.word_list, steepness=steepness, percentile=percentile)

    def choose_guess(self, candidates: set[str], history: list[tuple[str, str]]) -> str:
        """
        Choose the guess with the highest expected information gain (entropy).
        Entropy is calculated based on the current set of candidates and their prior probabilities.
        """
        if not candidates:
            raise ValueError("Candidates set cannot be None or empty.") # could also return the first word in the word list
        
        if len(candidates) == 1:
            return next(iter(candidates)) # Only one candidate left, return it

        opening = len(candidates) == len(self.answers)
        if opening and self.key in self._openers:
            return self._openers[self.key]

        # Normalize prior weights across remaining candidates
        total_weight = sum(self.priors[w] for w in candidates)
        if total_weight == 0:
            candidate_probs = {w: 1.0 / len(candidates) for w in candidates}
        else:
            candidate_probs = {w: self.priors[w] / total_weight for w in candidates}

        current_uncertainty = -sum(p * math.log2(p) for p in candidate_probs.values() if p > 0)
        best_guess = next(iter(candidates)) # Default to next candidate if no better guess is found
        min_expected_guesses = float('inf') 

        columns = [self.index[w] for w in candidate_probs]
        patterns = self.table[:, columns]
        probs = np.array(list(candidate_probs.values()))
        candidate_set = set(candidates)

        # Every valid word is scored, including ones already ruled out
        for guess, row in zip(self.word_list, patterns):
            h = entropy_of(row, probs) # expected entropy for the guess
            p_win = candidate_probs.get(guess, 0.0)
            remaining_uncertainty = max(0.0, current_uncertainty - h)
            expected_extra_guesses = 1.0 + (remaining_uncertainty * 0.35)
            expected_turns = p_win * 1.0 + (1.0 - p_win) * (1.0 + expected_extra_guesses)
            
            # Select the guess with the highest expected information gain (entropy)
            if expected_turns < min_expected_guesses:
                min_expected_guesses = expected_turns
                best_guess = guess
            elif math.isclose(expected_turns, min_expected_guesses):
                # If entropies are equal, prefer guesses that are candidates themselves
                if guess in candidate_set and best_guess not in candidate_set:
                    best_guess = guess

        if opening:
            self._openers[self.key] = best_guess

        return best_guess
