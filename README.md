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

## Results

Each agent played one game per answer word, with a limit of six guesses. Agents start with every valid word as a candidate, not only the answer list.

| Length | Valid words | Answer words |
|---|---|---|
| 5 | 3,087 | 765 |
| 6 | 4,313 | 813 |
| 7 | 4,823 | 781 |
| 8 | 4,859 | 566 |
| 9 | 4,299 | 412 |
| 10 | 3,358 | 288 |

| Length | Agent | Success rate | Avg guesses | Elimination efficiency | Avg time per game (s) |
|---|---|---|---|---|---|
| 5 | Random | 96.21% | 4.14 | 81.00% | 0.009 |
| 5 | Frequency | 98.56% | 3.75 | 83.21% | 0.012 |
| 5 | Entropy | 100.00% | 3.47 | 87.01% | 0.119 |
| 6 | Random | 98.52% | 3.80 | 85.34% | 0.015 |
| 6 | Frequency | 99.88% | 3.43 | 86.39% | 0.053 |
| 6 | Entropy | 100.00% | 3.17 | 89.29% | 0.134 |
| 7 | Random | 99.74% | 3.42 | 87.48% | 0.029 |
| 7 | Frequency | 99.74% | 3.15 | 87.51% | 0.069 |
| 7 | Entropy | 100.00% | 2.92 | 90.36% | 0.146 |
| 8 | Random | 100.00% | 3.13 | 90.00% | 0.032 |
| 8 | Frequency | 100.00% | 2.88 | 90.03% | 0.077 |
| 8 | Entropy | 100.00% | 2.70 | 91.07% | 0.137 |
| 9 | Random | 100.00% | 2.85 | 90.37% | 0.053 |
| 9 | Frequency | 100.00% | 2.73 | 88.21% | 0.076 |
| 9 | Entropy | 100.00% | 2.47 | 89.25% | 0.113 |
| 10 | Random | 100.00% | 2.73 | 90.37% | 0.050 |
| 10 | Frequency | 100.00% | 2.49 | 89.21% | 0.061 |
| 10 | Entropy | 100.00% | 2.38 | 90.00% | 0.083 |

Average guesses counts solved games only. Times depend on the computer used. Entropy Agent times exclude building its pattern lookup table.

### Findings

- The Entropy Agent solved every game. It had the highest or joint-highest success rate at every length.
- The Frequency Agent needed fewer guesses than the Random Agent at every length.
- Elimination efficiency was highest for the Entropy Agent at lengths 5–8, but not at 9 or 10.
- The Entropy Agent was the slowest per game at every length.

## Sources

The Entropy Agent draws on:

1. G. Sanderson (3Blue1Brown), "Solving Wordle using information theory," YouTube, 2022. https://www.youtube.com/watch?v=v68zYyaEmEA
2. C. E. Shannon, "A Mathematical Theory of Communication," *Bell System Technical Journal*, 1948.
3. D. Jurafsky and J. H. Martin, *Speech and Language Processing*, ch. 3, N-gram Language Models.

Word data comes from WordNet (through NLTK) and `wordfreq`.

## Primary Group Contributions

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

