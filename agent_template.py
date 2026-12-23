from abc import ABC, abstractmethod
from collections import Counter
from collections.abc import Iterable
from typing import TypedDict


class PlayResult(TypedDict):
    solved: bool
    guesses: int
    candidate_counts: list[int]


def get_feedback(guess: str, secret: str) -> str:
    n = len(guess)
    result = ["B"] * n
    remaining = Counter()
    for i in range(n):
        if guess[i] == secret[i]:
            result[i] = "G"
        else:
            remaining[secret[i]] += 1
    for i in range(n):
        if result[i] == "B" and remaining[guess[i]] > 0:
            result[i] = "Y"
            remaining[guess[i]] -= 1
    return "".join(result)


def filter_candidates(candidates: Iterable[str], guess: str, feedback: str) -> list[str]:
    return [w for w in candidates if get_feedback(guess, w) == feedback]


class WordleAgent(ABC):
    def __init__(
        self,
        valid_words: set[str],
        answers: list[str],
        length: int
    ):
        self.valid_words = set(valid_words)
        self.answers = list(answers)
        self.length = length
        self.reset()

    def reset(self):
        self.candidates = list(self.answers)
        self.history = []
        self.candidate_counts = []

    @abstractmethod
    def choose_guess(
        self,
        candidates: Iterable[str],
        history: list[tuple[str, str]]
    ) -> str:
        pass

    def validate(self, guess: str) -> str | None:
        guess = guess.strip().lower()
        if not guess:
            return "Empty input"
        if not guess.isalpha():
            return "Letters only"
        if len(guess) != self.length:
            return "Wrong length"
        if guess not in self.valid_words:
            return "Not in word list"
        if guess in [g for g, _ in self.history]:
            return "Already guessed"
        return None
    
    def update(self, guess: str, feedback: str):
        self.history.append((guess, feedback))
        self.candidates = filter_candidates(self.candidates, guess, feedback)
        self.candidate_counts.append(len(self.candidates))

    def play(self, secret: str, max_guesses=6) -> PlayResult:
        self.reset()
        for turn in range(1, max_guesses + 1):
            guess = self.choose_guess(self.candidates, self.history)
            error = self.validate(guess)
            if error:
                raise ValueError(f"Agent made an invalid guess '{guess}': {error}")
            self.update(guess, get_feedback(guess, secret))
            if guess == secret:
                return {"solved":True, "guesses":turn, "candidate_counts":self.candidate_counts}
        return {"solved":False, "guesses":max_guesses, "candidate_counts":self.candidate_counts}