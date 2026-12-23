#agents/random_agent.py

import random
from agent_template import WordleAgent

class RandomAgent(WordleAgent):

    def __init__(self, valid_words, answers, length, seed=None):
        super().__init__(valid_words, answers, length)
        self.rng = random.Random(seed)


    def choose_guess(self, candidates, history):

        if not candidates:
            raise ValueError("No candidates remaining")
        
        # Sorting guarantees identical ordering across different Python runs
        return self.rng.choice(sorted(candidates))
    
