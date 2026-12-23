#demo_random.py
import random

from agents.random_agent import RandomAgent
from agent_template import get_feedback
from word_loader import load_words

length = int(input("Enter word length (5-10): "))
words = load_words(length)

agent = RandomAgent(words, words, length)

secret = random.choice(words)

print(f"\nInitial candidates: {len(agent.candidates)}")

for turn in range(1, 7):

    guess = agent.choose_guess(agent.candidates, agent.history)
    feedback = get_feedback(guess, secret)

    agent.update(guess, feedback)

    print(f"\nGuess {turn}: {guess.upper()}")
    print(f"Feedback: {feedback}")
    print(f"Remaining candidates: {len(agent.candidates)}")

    if guess == secret:
        print(f"\nSolved in {turn} guesses!")
        break

else:
    print("\nFailed to solve within six guesses.")

print(f"Secret word: {secret.upper()}")
