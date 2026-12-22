# Task 2: Chess Bot Tournament

## Approach
This bot implements a classical chess search engine in pure Python using `python-chess`:
- **Search Algorithm:** Iterative deepening Negamax with Alpha-Beta pruning and a Quiescence search to reduce horizon-effect blunders on tactical captures and promotions.
- **Move Ordering:** MVV-LVA (Most Valuable Victim - Least Valuable Attacker), promotions, checks, and principal variation (previous depth's best move) ordering.
- **Evaluation Function:** Material balance combined with Piece-Square Tables (PST) for all pieces, including separate middlegame and endgame King tables.
- **Time Management:** Hard time cutoff at 0.85s per move via `time.perf_counter()`, falling back to the best move from the last fully completed depth to stay safely within the 1.0s limit.

## Training Data & External Sources
- No ML weights, training data, opening books, or external chess engines are used.
- Standard piece-square table values are adapted from standard simplified evaluation heuristics.