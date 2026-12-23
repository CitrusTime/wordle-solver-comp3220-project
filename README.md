# Wordle Warriors: A Comparative Analysis of Intelligent Solving Strategies

## Project Overview

Wordle Warriors is an artificial intelligence project developed for COMP3220 – Principles of Artificial Intelligence.

The project compares three intelligent solving strategies in a word-guessing environment:
- **Random Agent (Baseline)**: picks any remaining candidate (seed 67 in the evaluation)
- **Letter Frequency Agent:** scores each candidate by how common its distinct letters are among the remaining candidates, and picks the highest.
- **Entropy Agent:** computes each valid word's expected information, H(G) = −Σ p(x) log₂ p(x), over the feedback patterns x. It estimates word likelihood with a character trigram model and picks the guess with the fewest expected turns.

The objective is to investigate the effectiveness and computational efficiency of each strategy across word lengths of 5–10 letters.

## Problem Definition

Wordle is a game of finding a hidden word in six guesses. After each guess, every letter is marked green (right letter, right place), yellow (right letter, wrong place) or gray (not in the word, or no further copies of it). This project extends the game to words of 5–10 letters.

- **Input:** a word length, a secret word, and the feedback from earlier guesses.
- **Output:** the next guess, and whether the word was solved within six guesses.
- **Success measures:** success rate, average guesses, execution time and candidate elimination efficiency.
- **Baseline:** the Random Agent.

## Setup and Running

You need Python 3.10 or later and Git. Five steps:

1. `git clone https://github.com/CitrusTime/wordle-solver-comp3220-project.git`, then `cd wordle-solver-comp3220-project`
2. `python -m pip install nltk wordfreq better-profanity numpy pywebview`
3. `python -m nltk.downloader wordnet`
4. `python generate_words.py` (builds the word lists in `data/`, replacing any existing ones)
5. `python wordle_gui.py`

On Linux, `pywebview` may also need a GUI backend, for example `python -m pip install "pywebview[qt]"`.

The interface lets you play alone or with an agent's suggestions. The autonomous solver panel lets an agent play by itself.

Other commands:

| Task | Command |
|---|---|
| Random agent demo | `python demo_random.py` |
| Unit tests | `python -m unittest` |
| Evaluation (writes `WordleResults.csv`) | `python evaluation_harness.py` |

## Project Structure

```text
wordle-solver-comp3220-project/
├── agents/
│   ├── entropy_agent.py       # Entropy Agent
│   ├── frequency_agent.py     # Letter Frequency Agent
│   └── random_agent.py        # Random Agent (baseline)
├── data/
│   ├── answers_5.txt ... answers_10.txt   # Secret words by length
│   └── words_5.txt ... words_10.txt       # Valid guesses by length
├── tests/
│   ├── __init__.py
│   ├── test_agent_template.py
│   ├── test_entropy_agent.py
│   ├── test_random_agent.py
│   └── test_word_loader.py
├── webui/
│   ├── app.js                 # Interface logic
│   ├── index.html             # Page layout
│   └── style.css              # Styling
├── .gitignore
├── agent_template.py          # Shared agent logic, feedback and candidate filtering 
├── demo_random.py             # Command-line demo
├── evaluation_harness.py      # Agent comparison
├── generate_words.py          # Builds the word lists
├── README.md
├── word_loader.py             # Loads the word lists
└── wordle_gui.py              # Desktop application
```

## Sources

The Entropy Agent draws on:

1. G. Sanderson (3Blue1Brown), "Solving Wordle using information theory," YouTube, 2022. https://www.youtube.com/watch?v=v68zYyaEmEA
2. C. E. Shannon, "A Mathematical Theory of Communication," *Bell System Technical Journal*, 1948.
3. D. Jurafsky and J. H. Martin, *Speech and Language Processing*, ch. 3, N-gram Language Models.

Word data comes from WordNet (through NLTK) and `wordfreq`.

## Group Contributions

| Member | Contribution |
|---|---|
| Kira Hall (620140743) | Random Agent, word generation, word loader, seeded randomness |
| Jevaughn Johnson (620173043) | Letter Frequency Agent and evaluation harness |
| Alonzo Brown (620173600) | Entropy Agent and graphical user interface |
| Kaydeen Tucker (620142180) | Shared agent template, feedback processing, candidate filtering and gameplay modes |

## Group AI Use Statement

| Tool | Used for and how |
|---|---|
| Google Gemini | Helped in researching and turning the trigram model and weighted entropy scoring into Python |
| Claude | Sped up the entropy calculation with NumPy (marked in `entropy_agent.py`) |
| Claude | Code review, and drafting this README |
| ChatGPT | Programming guidance and debugging  |

