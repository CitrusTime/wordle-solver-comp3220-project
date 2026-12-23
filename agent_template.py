#agent_template.py
from abc import ABC, abstractmethod
from collections import Counter
from typing import TypedDict

Feedback = str  # e.g. "GYBBG"
History = list[tuple[str, Feedback]]  # [(guess, feedback), ...]


class PlayResult(TypedDict):
    solved: bool
    guesses: int
    candidate_counts: list[int]


class StepResult(TypedDict):
    guess: str
    feedback: Feedback
    solved: bool
    candidates_left: int
    turn: int


class Suggestion(TypedDict):
    guess: str
    candidates_left: int


def get_feedback(guess: str, secret: str) -> Feedback:
    n = len(guess)
    result = ["B"] * n
    remaining: Counter[str] = Counter()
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


def filter_candidates(candidates: list[str], guess: str, feedback: Feedback) -> list[str]:
    return [w for w in candidates if get_feedback(guess, w) == feedback]


class WordleAgent(ABC):
    def __init__(self, valid_words: list[str], answers: list[str], length: int) -> None:
        self.valid_words: set[str] = set(valid_words)
        self.answers: list[str] = list(answers)
        self.length: int = length
        self.reset()

    def reset(self) -> None:
        self.candidates: list[str] = list(self.answers)
        self.history: History = []
        self.candidate_counts: list[int] = []

    @abstractmethod
    def choose_guess(self, candidates: list[str], history: History) -> str:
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

    def update(self, guess: str, feedback: Feedback) -> None:
        self.history.append((guess, feedback))
        self.candidates = filter_candidates(self.candidates, guess, feedback)
        self.candidate_counts.append(len(self.candidates))

    def _apply(self, guess: str, secret: str) -> StepResult:
        feedback = get_feedback(guess, secret)
        self.update(guess, feedback)
        return {
            "guess": guess,
            "feedback": feedback,
            "solved": guess == secret,
            "candidates_left": len(self.candidates),
            "turn": len(self.history),
        }

    def step(self, secret: str) -> StepResult:
        secret = secret.strip().lower()
        if not self.candidates:
            raise ValueError("No candidates left. Is the secret in the answer list?")
        guess = self.choose_guess(self.candidates, self.history)
        error = self.validate(guess)
        if error:
            raise ValueError(f"Agent made an invalid guess '{guess}': {error}")
        return self._apply(guess, secret)

    def submit_guess(self, guess: str, secret: str) -> StepResult:
        guess = guess.strip().lower()
        error = self.validate(guess)
        if error:
            raise ValueError(error)
        return self._apply(guess, secret.strip().lower())

    def get_suggestion(self) -> Suggestion:
        if not self.candidates:
            raise ValueError("No candidates left to suggest from.")
        guess = self.choose_guess(self.candidates, self.history)
        error = self.validate(guess)
        if error:
            raise ValueError(f"Agent suggested an invalid guess '{guess}': {error}")
        return {"guess": guess, "candidates_left": len(self.candidates)}

    def play(self, secret: str, max_guesses: int = 6) -> PlayResult:
        self.reset()
        for _ in range(max_guesses):
            result = self.step(secret)
            if result["solved"]:
                return {
                    "solved": True,
                    "guesses": result["turn"],
                    "candidate_counts": self.candidate_counts,
                }
        return {
            "solved": False,
            "guesses": max_guesses,
            "candidate_counts": self.candidate_counts,
        }
