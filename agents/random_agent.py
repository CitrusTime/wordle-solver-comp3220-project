import random
from agent_template import WordleAgent


class RandomAgent(WordleAgent):

    def choose_guess(self, candidates, history):

        if not candidates:
            raise ValueError("No candidates remaining")

        return random.choice(candidates)
    