import time
import chess

# ==========================================
# Piece Values & Piece-Square Tables (White's perspective)
# ==========================================
PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000,
}

# Tables are ordered from rank 8 (index 0) down to rank 1 (index 7)
# We flip them for White using chess.square_mirror() when indexing.
PAWN_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
   50, 50, 50, 50, 50, 50, 50, 50,
   10, 10, 20, 30, 30, 20, 10, 10,
    5,  5, 10, 25, 25, 10,  5,  5,
    0,  0,  0, 20, 20,  0,  0,  0,
    5, -5,-10,  0,  0,-10, -5,  5,
    5, 10, 10,-20,-20, 10, 10,  5,
    0,  0,  0,  0,  0,  0,  0,  0
]

KNIGHT_TABLE = [
  -50,-40,-30,-30,-30,-30,-40,-50,
  -40,-20,  0,  0,  0,  0,-20,-40,
  -30,  0, 10, 15, 15, 10,  0,-30,
  -30,  5, 15, 20, 20, 15,  5,-30,
  -30,  0, 15, 20, 20, 15,  0,-30,
  -30,  5, 10, 15, 15, 10,  5,-30,
  -40,-20,  0,  5,  5,  0,-20,-40,
  -50,-40,-30,-30,-30,-30,-40,-50
]

BISHOP_TABLE = [
  -20,-10,-10,-10,-10,-10,-10,-20,
  -10,  0,  0,  0,  0,  0,  0,-10,
  -10,  0,  5, 10, 10,  5,  0,-10,
  -10,  5,  5, 10, 10,  5,  5,-10,
  -10,  0, 10, 10, 10, 10,  0,-10,
  -10, 10, 10, 10, 10, 10, 10,-10,
  -10,  5,  0,  0,  0,  0,  5,-10,
  -20,-10,-10,-10,-10,-10,-10,-20
]

ROOK_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
    5, 10, 10, 10, 10, 10, 10,  5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
    0,  0,  0,  5,  5,  0,  0,  0
]

QUEEN_TABLE = [
  -20,-10,-10, -5, -5,-10,-10,-20,
  -10,  0,  0,  0,  0,  0,  0,-10,
  -10,  0,  5,  5,  5,  5,  0,-10,
   -5,  0,  5,  5,  5,  5,  0, -5,
    0,  0,  5,  5,  5,  5,  0, -5,
  -10,  5,  5,  5,  5,  5,  0,-10,
  -10,  0,  5,  0,  0,  0,  0,-10,
  -20,-10,-10, -5, -5,-10,-10,-20
]

KING_MID_TABLE = [
  -30,-40,-40,-50,-50,-40,-40,-30,
  -30,-40,-40,-50,-50,-40,-40,-30,
  -30,-40,-40,-50,-50,-40,-40,-30,
  -30,-40,-40,-50,-50,-40,-40,-30,
  -20,-30,-30,-40,-40,-30,-30,-20,
  -10,-20,-20,-20,-20,-20,-20,-10,
   20, 20,  0,  0,  0,  0, 20, 20,
   20, 30, 10,  0,  0, 10, 30, 20
]

KING_END_TABLE = [
  -50,-40,-30,-20,-20,-30,-40,-50,
  -30,-20,-10,  0,  0,-10,-20,-30,
  -30,-10, 20, 30, 30, 20,-10,-30,
  -30,-10, 30, 40, 40, 30,-10,-30,
  -30,-10, 30, 40, 40, 30,-10,-30,
  -30,-10, 20, 30, 30, 20,-10,-30,
  -30,-30,  0,  0,  0,  0,-30,-30,
  -50,-30,-30,-30,-30,-30,-30,-50
]

PST = {
    chess.PAWN: PAWN_TABLE,
    chess.KNIGHT: KNIGHT_TABLE,
    chess.BISHOP: BISHOP_TABLE,
    chess.ROOK: ROOK_TABLE,
    chess.QUEEN: QUEEN_TABLE,
    chess.KING: KING_MID_TABLE  # Default to mid-game table
}

# Precompute mirrored index lookups for speed
WHITE_PST_IDX = [chess.square_mirror(sq) for sq in range(64)]

MATE_SCORE = 100000
TIME_LIMIT = 0.85  # Safety buffer below the 1.0s sandbox limit


class SearchTimeout(Exception):
    pass


def evaluate(board: chess.Board) -> int:
    """Static evaluation from the perspective of the side to move."""
    if board.is_checkmate():
        return -MATE_SCORE
    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    score = 0
    # Detect endgame (no queens or very low material)
    queens = len(board.pieces(chess.QUEEN, chess.WHITE)) + len(board.pieces(chess.QUEEN, chess.BLACK))
    is_endgame = queens == 0

    for piece_type in (chess.PAWN, chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN):
        val = PIECE_VALUES[piece_type]
        table = PST[piece_type]

        for sq in board.pieces(piece_type, chess.WHITE):
            score += val + table[WHITE_PST_IDX[sq]]
        for sq in board.pieces(piece_type, chess.BLACK):
            score -= val + table[sq]

    king_table = KING_END_TABLE if is_endgame else KING_MID_TABLE
    w_king = board.king(chess.WHITE)
    b_king = board.king(chess.BLACK)
    if w_king is not None:
        score += king_table[WHITE_PST_IDX[w_king]]
    if b_king is not None:
        score -= king_table[b_king]

    return score if board.turn == chess.WHITE else -score


def move_order_score(board: chess.Board, move: chess.Move, best_move: chess.Move = None) -> int:
    """MVV-LVA move ordering to maximize Alpha-Beta cutoffs."""
    if best_move is not None and move == best_move:
        return 1_000_000

    score = 0
    if board.is_capture(move):
        if board.is_en_passant(move):
            victim_val = PIECE_VALUES[chess.PAWN]
        else:
            victim = board.piece_at(move.to_square)
            victim_val = PIECE_VALUES[victim.piece_type] if victim else 0
        attacker = board.piece_at(move.from_square)
        attacker_val = PIECE_VALUES[attacker.piece_type] if attacker else 0
        score += 10_000 + (victim_val * 10 - attacker_val)

    if move.promotion is not None:
        score += 9_000 + PIECE_VALUES.get(move.promotion, 0)

    if board.gives_check(move):
        score += 500

    return score


def quiescence(board: chess.Board, alpha: int, beta: int, deadline: float) -> int:
    """Extends search for captures/promotions to prevent horizon-effect blunders."""
    if time.perf_counter() >= deadline:
        raise SearchTimeout()

    stand_pat = evaluate(board)
    if stand_pat >= beta:
        return beta
    if stand_pat > alpha:
        alpha = stand_pat

    # Only search captures and promotions
    moves = [m for m in board.legal_moves if board.is_capture(m) or m.promotion is not None]
    moves.sort(key=lambda m: move_order_score(board, m), reverse=True)

    for move in moves:
        board.push(move)
        try:
            score = -quiescence(board, -beta, -alpha, deadline)
        finally:
            board.pop()

        if score >= beta:
            return beta
        if score > alpha:
            alpha = score

    return alpha


def negamax(board: chess.Board, depth: int, alpha: int, beta: int, ply: int, deadline: float) -> int:
    """Negamax with Alpha-Beta pruning."""
    if time.perf_counter() >= deadline:
        raise SearchTimeout()

    if board.is_repetition(2) or board.is_fifty_moves():
        return 0

    if board.is_checkmate():
        return -MATE_SCORE + ply

    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    if depth <= 0:
        return quiescence(board, alpha, beta, deadline)

    legal_moves = list(board.legal_moves)
    legal_moves.sort(key=lambda m: move_order_score(board, m), reverse=True)

    best_score = -MATE_SCORE - 1
    for move in legal_moves:
        board.push(move)
        try:
            score = -negamax(board, depth - 1, -beta, -alpha, ply + 1, deadline)
        finally:
            board.pop()

        if score > best_score:
            best_score = score
        if score > alpha:
            alpha = score
        if alpha >= beta:
            break

    return best_score


def get_move(fen: str) -> str:
    """
    Required entry point for Task 2.
    Takes a standard-chess FEN string and returns exactly one legal UCI move string.
    """
    start_time = time.perf_counter()
    deadline = start_time + TIME_LIMIT

    board = chess.Board(fen)
    legal_moves = list(board.legal_moves)

    if not legal_moves:
        return ""
    if len(legal_moves) == 1:
        return legal_moves[0].uci()

    best_move = legal_moves[0]

    # Iterative deepening from depth 1 upwards until time runs out
    for depth in range(1, 6):
        try:
            current_best_move = best_move
            current_best_score = -MATE_SCORE - 1
            alpha = -MATE_SCORE - 1
            beta = MATE_SCORE + 1

            ordered_moves = sorted(
                legal_moves,
                key=lambda m: move_order_score(board, m, best_move),
                reverse=True,
            )

            for move in ordered_moves:
                if time.perf_counter() >= deadline:
                    raise SearchTimeout()

                board.push(move)
                try:
                    score = -negamax(board, depth - 1, -beta, -alpha, 1, deadline)
                finally:
                    board.pop()

                if score > current_best_score:
                    current_best_score = score
                    current_best_move = move
                if score > alpha:
                    alpha = score

            best_move = current_best_move

            # Stop early if forced mate is found
            if current_best_score >= MATE_SCORE - 100:
                break

        except SearchTimeout:
            # Time budget reached; fall back to the best move from the last completed depth
            break

    return best_move.uci()