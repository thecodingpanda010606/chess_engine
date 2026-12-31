import chess
import time

from evaluation import (
    evaluate_position,
    PIECE_VALUES
)

INFINITY = 10_000_000
MATE_SCORE = 1_000_000


# ==========================================
# MOVE ORDERING
# ==========================================

def order_moves(board):

    moves = list(board.legal_moves)

    def move_score(move):

        score = 0

        # Prioritize captures
        if board.is_capture(move):

            victim = board.piece_at(move.to_square)

            if victim:
                score += (
                    10 * PIECE_VALUES[victim.piece_type]
                )

        # Prioritize promotions
        if move.promotion:
            score += 10_000

        # Prioritize checks
        if board.gives_check(move):
            score += 500

        return score

    moves.sort(
        key=move_score,
        reverse=True
    )

    return moves


# ==========================================
# SEARCHER CLASS
# ==========================================

class Searcher:

    def __init__(self, progress_callback=None):

        self.nodes = 0

        self.progress_callback = progress_callback

        self.start_time = 0


    # ======================================
    # NEGAMAX + ALPHA-BETA PRUNING
    # ======================================

    def negamax(
        self,
        board,
        depth,
        alpha,
        beta,
        ply=0
    ):

        self.nodes += 1

        # Checkmate detection
        if board.is_checkmate():

            return -MATE_SCORE + ply, []

        # Draw detection
        if board.is_game_over(claim_draw=True):

            return 0, []

        # Leaf node evaluation
        if depth == 0:

            score = evaluate_position(board)

            # Convert White-perspective score
            # into the current player's perspective.

            if board.turn == chess.WHITE:

                return score, []

            return -score, []

        best_score = -INFINITY

        best_pv = []

        # Search promising moves first
        moves = order_moves(board)

        for move in moves:

            # Make hypothetical move
            board.push(move)

            # Search opponent's response
            score, child_pv = self.negamax(
                board,
                depth - 1,
                -beta,
                -alpha,
                ply + 1
            )

            # Reverse score perspective
            score = -score

            # Undo hypothetical move
            board.pop()

            # Update best move
            if score > best_score:

                best_score = score

                best_pv = [move] + child_pv

            # Update alpha
            alpha = max(alpha, score)

            # Alpha-Beta Pruning
            if alpha >= beta:

                break

        return best_score, best_pv


    # ======================================
    # ITERATIVE DEEPENING
    # ======================================

    def search(self, board, max_depth=4):

        self.nodes = 0

        self.start_time = time.perf_counter()

        best_move = None

        best_score = 0

        best_pv = []

        # Preserve the root player's perspective.
        root_perspective = board.turn

        # Search depth 1, then 2, then 3...
        for depth in range(1, max_depth + 1):

            score, pv = self.negamax(
                board,
                depth,
                -INFINITY,
                INFINITY
            )

            # Update best result
            if pv:

                best_move = pv[0]

                best_pv = pv

            best_score = score

            # Calculate search statistics
            elapsed = (
                time.perf_counter() - self.start_time
            )

            nps = (
                self.nodes / elapsed
                if elapsed > 0
                else 0
            )

            # Progress information
            info = {

                "depth": depth,

                "nodes": self.nodes,

                "time": elapsed,

                "nps": nps,

                "score": best_score,

                "best_move": best_move,

                "pv": best_pv,

                # Important perspective correction:
                # Score is from the root player's
                # perspective, not always White's.

                "perspective": root_perspective
            }

            # Send progress to graphical interface
            if self.progress_callback:

                self.progress_callback(info)

        # Return final search result
        return {

            "best_move": best_move,

            "score": best_score,

            "depth": max_depth,

            "nodes": self.nodes,

            "time": (
                time.perf_counter() - self.start_time
            ),

            "pv": best_pv,

            "perspective": root_perspective
        }
