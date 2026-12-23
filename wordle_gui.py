#wordle_gui.py
"""
Wordle Solver desktop GUI built with pywebview (HTML/CSS/JS frontend + Python backend).

Reuses the existing solver agents unchanged:
    agents/random_agent.py      -> RandomAgent
    agents/frequency_agent.py   -> FrequencyAgent
    agents/entropy_agent.py     -> EntropyAgent
    agent_template.py           -> WordleAgent, get_feedback, filter_candidates
    word_loader.py              -> load_words

Modes:
 * manual   - play by yourself (computer picks or you supply the secret)
 * assisted - play yourself, but pick an agent to suggest guesses

The Autonomous Solver panel is always available and runs an agent by itself.
It can be started at any time -- even while a manual/assisted game is in
progress -- and can optionally seed its state from the current game.
"""

import sys
import random
import threading
import time
from pathlib import Path
from typing import Literal, TypedDict

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import webview  # noqa: E402
from word_loader import load_words, load_answers  # noqa: E402
from agent_template import WordleAgent, get_feedback, filter_candidates  # noqa: E402
from agents.random_agent import RandomAgent  # noqa: E402
from agents.frequency_agent import FrequencyAgent  # noqa: E402
from agents.entropy_agent import EntropyAgent  # noqa: E402


AgentName = Literal['random', 'frequency', 'entropy']
GameMode = Literal['manual', 'assisted']
GameStatus = Literal['idle', 'playing', 'won', 'lost']
SolverStatus = Literal['idle', 'running', 'solved', 'failed', 'stopped']


class GuessRecord(TypedDict):
    word: str
    feedback: str

class GameState(TypedDict):
    mode: GameMode | Literal['unset']
    status: GameStatus
    length: int
    turn: int
    max_guesses: int
    guesses: list[GuessRecord]
    candidates: int
    candidate_list: list[str]
    secret: str | None
    message: str | None
    suggestion: str | None
    agent_name: AgentName | Literal['']

class SolverState(TypedDict):
    solver_status: SolverStatus
    solver_agent: AgentName | None
    solver_length: int
    solver_turn: int
    solver_guesses: list[GuessRecord]
    solver_candidates: int
    solver_secret: str | None
    solver_log: list[str]
    solver_running: bool

class CombinedState(GameState, SolverState):
    pass

class SeedState(TypedDict):
    """What the solver copies from the on-screen game."""
    guesses: list[GuessRecord]
    secret_word: str

class SuggestionResponse(TypedDict):
    suggestion: str | None
    candidates: int


AGENT_CLASSES: dict[AgentName, type[WordleAgent]] = {
    'random': RandomAgent,
    'frequency': FrequencyAgent,
    'entropy': EntropyAgent,
}

AGENT_LABELS: dict[AgentName, str] = {
    'random': 'Random',
    'frequency': 'Frequency (letter-heuristic)',
    'entropy': 'Entropy (information-based)',
}


WORD_LENGTHS = list(range(5, 11))
MAX_GUESSES = 6

def create_agent(
    name: AgentName,
    valid_words: set[str],
    answers: list[str],
    length: int
) -> WordleAgent:
    """Instantiate an agent by name, normalising the different constructor shapes."""
    return AGENT_CLASSES[name](valid_words, answers, length)


class GameSession:
    """The on-screen game the human plays (manual or assisted)."""
    def __init__(self):
        self.mode: GameMode | Literal['unset'] = 'unset'
        self.agent: WordleAgent | None = None
        self.agent_name: AgentName | Literal[''] = ''
        self.length = 5
        self.secret: str | None = None
        self.valid_words: set[str] = set()
        self.answers: list[str] = []
        self.guesses: list[GuessRecord] = []  # [{'word': str, 'feedback': str}]
        self.candidates: list[str]  = []
        self.status: GameStatus = 'idle'
        self.message: str | None = None
        self.suggestion: str | None = None

    def start(
        self,
        mode: GameMode,
        agent_name: AgentName,
        length: int,
        secret_source: str,
        custom_secret: str
    ) -> GameState:
        words = load_words(length)
        answers = load_answers(length)

        if secret_source == 'custom':
            word = (custom_secret or '').strip().lower()
            if not word:
                raise ValueError('Please enter a custom secret word.')
            
            if len(word) != length:
                raise ValueError(f'Custom word must be {length} letters.')
            
            if not word.isalpha():
                raise ValueError('Custom word must contain letters only.')
            
            if word not in load_answers(length):
                raise ValueError(f'"{word}" is not in the {length}-letter answer list.')
            
            secret = word
        else:
            secret = random.choice(load_answers(length))

        self.mode = mode
        self.agent_name = agent_name
        self.length = length
        self.secret = secret
        self.status = 'playing'
        self.guesses = []
        self.candidates = []
        self.message = ''
        self.suggestion = None
        self.valid_words = set(words)
        self.answers = list(self.valid_words)
        self.candidates = list(self.answers)
        
        if mode == 'assisted':
            self.agent = create_agent(agent_name, self.valid_words, self.answers, length)
            self.suggestion = self.get_suggestion()
            
        return self._state()

    def submit_guess(self, guess: str) -> GameState:
        if self.status != 'playing':
            return self._state()

        guess = (guess or '').strip().lower()
        if not guess:
            self.message = 'Type a word first.'
            return self._state()
        
        if not guess.isalpha():
            self.message = 'Letters only.'
            return self._state()
        
        if len(guess) != self.length:
            self.message = f'Word must be {self.length} letters.'
            return self._state()
        
        if guess not in set(self.valid_words):
            self.message = 'Not in word list.'
            return self._state()
        
        if any(g['word'] == guess for g in self.guesses):
            self.message = 'Already guessed.'
            return self._state()

        assert self.secret is not None
        feedback = get_feedback(guess, self.secret)
        self.guesses.append({'word': guess, 'feedback': feedback})
        self.candidates = filter_candidates(self.candidates, guess, feedback)

        if guess == self.secret:
            self.status = 'won'
            self.message = f'You solved it! The word was {self.secret.upper()}.'
        elif len(self.guesses) >= MAX_GUESSES:
            self.status = 'lost'
            self.message = f'Game over. The word was {self.secret.upper()}.'
        else:
            self.message = f'Guess {len(self.guesses)}/{MAX_GUESSES}'

        if self.mode == 'assisted' and self.status == 'playing':
            assert self.agent is not None
            history = [(g['word'], g['feedback']) for g in self.guesses]
            self.suggestion = self.agent.choose_guess(self.candidates, history)

        return self._state()

    def get_suggestion(self) -> str | None:
        if self.mode != 'assisted' or not self.agent or self.status != 'playing':
            return None
        history = [(g['word'], g['feedback']) for g in self.guesses]
        return self.agent.choose_guess(self.candidates, history)

    def _state(self) -> GameState:
        return {
            'mode': self.mode,
            'status': self.status,
            'length': self.length,
            'turn': len(self.guesses),
            'max_guesses': MAX_GUESSES,
            'guesses': self.guesses,
            'candidates': len(self.candidates),
            'candidate_list': self.candidates[:50],
            'secret': self.secret if self.status in ('won', 'lost') else None,
            'message': self.message,
            'suggestion': self.suggestion if self.mode == 'assisted' else None,
            'agent_name': self.agent_name,
        }

class SolverSession:
    """Independent agent-only solver. Runs by itself, even mid-other-game."""
    def __init__(self):
        self.agent: WordleAgent | None = None
        self.agent_name: AgentName | None = None
        self.length: int = 5
        self.secret: str | None = None
        self.valid_words: list[str] = []
        self.answers: list[str] = []
        self.guesses: list[GuessRecord] = []
        self.candidates: list[str] = []
        self.status: SolverStatus = 'idle'
        self.log: list[str] = []
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        # Reentrant: _add_log locks again while the lock is already held
        self._lock = threading.RLock()

    def _add_log(self, text: str):
        with self._lock:
            self.log.append(text)

    def start(
        self,
        agent_name: AgentName,
        secret_source: str,
        custom_secret: str,
        length: int,
        seed_from_current: bool,
        seed: SeedState | None
    ):
        self.stop()
        self.agent_name = agent_name
        self.length = length
        self.status = 'running'
        self.guesses = []
        self.candidates = []
        self.log = []
        self._stop = threading.Event()  # fresh per run, so an old thread stays stopped

        words = load_words(length)
        valid_words = set(words)
        answers = list(valid_words)
        self.candidates = list(answers)
        
        self.agent = create_agent(agent_name, valid_words, answers, length)

        # Determine the secret the agent must find.
        if secret_source == 'custom':
            word = (custom_secret or '').strip().lower()
            if not word:
                self.status = 'failed'
                self._add_log('Error: custom secret is empty.')
                return self._state()
            if word not in load_answers(length):
                self.status = 'failed'
                self._add_log('Error: invalid custom secret.')
                return self._state()
            self.secret = word
        else:
            self.secret = random.choice(load_answers(length))

        # Seeding only makes sense against the on-screen game's own secret
        if seed_from_current and seed:
            self.secret = seed['secret_word']

        # Optionally seed from the current (human) game so the agent can take over.
        if seed_from_current and seed:
            for g in seed['guesses']:
                w = g['word']
                fb = g['feedback']
                if w in set(valid_words):
                    self.guesses.append({'word': w, 'feedback': fb})
                    self.candidates = filter_candidates(self.candidates, w, fb)
                    self._add_log(f'Seeded: {w.upper()} -> {fb}  (candidates: {len(self.candidates)})')

        self._add_log(
            f'Autonomous solver started. Agent: {AGENT_LABELS.get(agent_name, agent_name)}, '
            f'length: {length}, candidates: {len(self.candidates)}'
        )

        self._thread = threading.Thread(
            target=self._run_autonomous,
            args=(self._stop,),
            daemon=True
        )
        self._thread.start()
        
        return self._state()
        
    def _run_autonomous(self, stop: threading.Event):
        assert self.agent is not None and self.secret is not None
        try:
            while not stop.is_set() and self.status == 'running':
                if len(self.guesses) >= MAX_GUESSES:
                    self.status = 'failed'
                    with self._lock:
                        self._add_log(f'Failed to solve within {MAX_GUESSES} guesses. Secret: {self.secret.upper()}')
                    break

                if not self.candidates:
                    self.status = 'failed'
                    with self._lock:
                        self._add_log('No candidates remain.')
                    break

                history = [(g['word'], g['feedback']) for g in self.guesses]
                guess = self.agent.choose_guess(self.candidates, history)
                if stop.is_set():  # stopped or restarted while thinking
                    break

                error = self.agent.validate(guess)
                if error:
                    with self._lock:
                        self.status = 'failed'
                        self._add_log(f'Agent error: {error}')
                    break

                feedback = get_feedback(guess, self.secret)
                self.guesses.append({'word': guess, 'feedback': feedback})
                self.candidates = filter_candidates(self.candidates, guess, feedback)
                self.agent.update(guess, feedback)

                with self._lock:
                    self._add_log(
                        f'Guess {len(self.guesses)}: {guess.upper()} -> {feedback}  '
                        f'(candidates: {len(self.candidates)})'
                    )

                if guess == self.secret:
                    self.status = 'solved'
                    with self._lock:
                        self._add_log(f'Solved in {len(self.guesses)} guesses! Secret: {self.secret.upper()}')
                    break

                stop.wait(0.7)  # pause so the UI can reflect each guess
        except Exception as exc:  # noqa: BLE001
            with self._lock:
                self.status = 'failed'
                self._add_log(f'Error: {exc}')


    def step(self) -> SolverState:
        """Perform exactly one solver guess (manual stepping)."""
        if self.status not in ('running', 'idle'):
            return self._state()
        
        if self.status == 'idle':
            return self._state()
        

        if self._thread:  # pause auto-play; keep the game open for stepping
            self._stop.set()
            self._thread.join()
            self._thread = None
            self._stop = threading.Event()
            if self.status != 'running':
                return self._state()

        if self._stop.is_set() or len(self.guesses) >= MAX_GUESSES or not self.candidates:
            self.status = 'failed'
            return self._state()

        history = [(g['word'], g['feedback']) for g in self.guesses]
        
        assert self.agent is not None and self.secret is not None
        guess = self.agent.choose_guess(self.candidates, history)
        error = self.agent.validate(guess)

        if error:
            self.status = 'failed'
            self._add_log(f'Agent error: {error}')
            return self._state()

        feedback = get_feedback(guess, self.secret)
        self.guesses.append({'word': guess, 'feedback': feedback})
        self.candidates = filter_candidates(self.candidates, guess, feedback)
        self.agent.update(guess, feedback)
        self._add_log(f'Guess {len(self.guesses)}: {guess.upper()} -> {feedback} (candidates: {len(self.candidates)})')

        if guess == self.secret:
            self.status = 'solved'
            self._add_log(f'Solved in {len(self.guesses)} guesses! Secret: {self.secret.upper()}')
        elif len(self.guesses) >= MAX_GUESSES:
            self.status = 'failed'
            self._add_log(f'Failed. Secret: {self.secret.upper()}')
        
        return self._state()


    def stop(self):
        self._stop.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)
        self._thread = None
        if self.status == 'running':
            self.status = 'stopped'


    def _state(self) -> SolverState:
        with self._lock:
            return {
                'solver_status': self.status,
                'solver_agent': self.agent_name,
                'solver_length': self.length,
                'solver_turn': len(self.guesses),
                'solver_guesses': self.guesses,
                'solver_candidates': len(self.candidates),
                'solver_secret': self.secret if self.status in ('solved', 'failed', 'stopped') else None,
                'solver_log': self.log[-80:],
                'solver_running': self.status == 'running',
            }


class WordleAPI:
    """pywebview-exposed API bridging the HTML frontend and the solver backend."""
    def __init__(self):
        self.game = GameSession()
        self.solver = SolverSession()

    # human game
    def new_game(
        self,
        mode: GameMode,
        agent_name: AgentName,
        length: int | str,
        secret_source: str,
        custom_secret: str | None
    ) -> GameState:
        try:
            length = int(length)
        except (TypeError, ValueError):
            length = 5
        return self.game.start(mode, agent_name, length, secret_source, custom_secret or '')


    def submit_guess(self, guess: str) -> GameState:
        return self.game.submit_guess(guess)


    def agent_suggest(self) -> SuggestionResponse:
        suggestion = self.game.get_suggestion()
        return {
            'suggestion': suggestion,
            'candidates': len(self.game.candidates),
        }

    # autonomous solver
    def solver_start(
        self,
        agent_name: AgentName,
        secret_source: str,
        custom_secret: str | None,
        length: int | str,
        seed_from_current: bool,
        current_game_state: CombinedState | None
    ) -> SolverState:
        try:
            length = int(length)
        except (TypeError, ValueError):
            length = 5

        seed: SeedState | None = None
        if seed_from_current:
            if self.game.status != 'playing' and self.game.secret is None:
                raise ValueError('Seeding needs a game that is still in progress.')

            if self.game.length != length:
                raise ValueError('Word length must match the current game to seed from it.')
            
            seed = {
                'guesses': list(self.game.guesses),
                'secret_word': self.game.secret
            }

        return self.solver.start(
            agent_name, secret_source, custom_secret or '', length,
            seed is not None, seed,
        )


    def solver_step(self) -> SolverState:
        return self.solver.step()


    def solver_stop(self) -> SolverState:
        self.solver.stop()
        return self.solver._state()

    # combined state
    def get_state(self) -> CombinedState:
        return {**self.game._state(), **self.solver._state()}


if __name__ == '__main__':
    api = WordleAPI()
    html_path = ROOT / 'webui' / 'index.html'
    window = webview.create_window(
        'Wordle Solver',
        html_path.as_uri(),
        js_api=api,
        width=1050,
        height=800,
        resizable=True,
        text_select=True,
    )
    webview.start()
