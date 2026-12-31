import pygame
import chess

from config import *
from engine import ChessEngine
from graphics.window import ChessWindow


def get_game_status(board):

    if board.is_checkmate():

        winner = (
            "Black" if board.turn == chess.WHITE
            else "White"
        )

        return "Checkmate! " + winner + " wins."

    if board.is_stalemate():
        return "Draw: Stalemate."

    if board.is_game_over(claim_draw=True):
        return "Game drawn."

    if board.is_check():
        return "Check!"

    return "Your turn."


def main():

    board = chess.Board()

    window = ChessWindow()

    engine = ChessEngine(depth=4)

    selected = None

    targets = []

    history = []

    thinking = False

    message = "Your turn."

    stats = {
        "depth": 0,
        "nodes": 0,
        "time": 0,
        "nps": 0,
        "score": 0,
        "best_move": "-",
        "pv": [],
        "perspective": chess.WHITE
    }

    running = True

    while running:

        # --------------------------------
        # HANDLE ENGINE MESSAGES
        # --------------------------------

        for msg in engine.get_messages():

            if msg["type"] == "progress":

                stats.update(msg["info"])

            elif msg["type"] == "finished":

                result = msg["result"]

                move = result["best_move"]

                if move is not None and not board.is_game_over():

                    move = chess.Move.from_uci(
                        move.uci()
                    )

                    if move in board.legal_moves:

                        history.append(
                            board.san(move)
                        )

                        board.push(move)

                thinking = False

                selected = None
                targets = []

                message = get_game_status(board)

            elif msg["type"] == "error":

                thinking = False

                message = "Engine error: " + msg["error"]

        # --------------------------------
        # START COMPUTER TURN
        # --------------------------------

        if (
            board.turn == chess.BLACK
            and not board.is_game_over(claim_draw=True)
            and not thinking
        ):

            engine.start(board)

            thinking = True

            message = "Computer is thinking..."

        # --------------------------------
        # HANDLE USER EVENTS
        # --------------------------------

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    running = False

                elif event.key == pygame.K_r:

                    if not thinking:

                        board.reset()

                        history.clear()

                        selected = None
                        targets = []

                        stats = {
                            "depth": 0,
                            "nodes": 0,
                            "time": 0,
                            "nps": 0,
                            "score": 0,
                            "best_move": "-",
                            "pv": [],
                            "perspective": chess.WHITE
                        }

                        message = "New game."

                elif event.key == pygame.K_u:

                    if not thinking:

                        # Undo the computer's move and
                        # the human's preceding move.

                        for _ in range(min(2, len(board.move_stack))):

                            board.pop()

                            if history:
                                history.pop()

                        selected = None
                        targets = []

                        message = get_game_status(board)

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if (
                    event.button == 1
                    and not thinking
                    and board.turn == chess.WHITE
                    and not board.is_game_over(claim_draw=True)
                ):

                    mx, my = event.pos

                    col = (
                        mx - BOARD_X
                    ) // SQUARE_SIZE

                    row = (
                        my - BOARD_Y
                    ) // SQUARE_SIZE

                    if (
                        0 <= col < 8
                        and 0 <= row < 8
                    ):

                        square = chess.square(
                            col,
                            7 - row
                        )

                        piece = board.piece_at(square)

                        if selected is None:

                            if (
                                piece is not None
                                and piece.color == chess.WHITE
                            ):

                                selected = square

                                targets = [
                                    move.to_square
                                    for move in board.legal_moves
                                    if move.from_square == selected
                                ]

                        else:

                            possible = [
                                move
                                for move in board.legal_moves
                                if (
                                    move.from_square == selected
                                    and move.to_square == square
                                )
                            ]

                            if possible:

                                # Automatically promote to queen.

                                move = next(
                                    (
                                        m for m in possible
                                        if m.promotion == chess.QUEEN
                                    ),
                                    possible[0]
                                )

                                history.append(
                                    board.san(move)
                                )

                                board.push(move)

                                selected = None
                                targets = []

                                message = "Move played."

                            elif (
                                piece is not None
                                and piece.color == chess.WHITE
                            ):

                                selected = square

                                targets = [
                                    move.to_square
                                    for move in board.legal_moves
                                    if move.from_square == selected
                                ]

                            else:

                                selected = None
                                targets = []

        # --------------------------------
        # DRAW EVERYTHING
        # --------------------------------

        window.draw(
            board,
            stats,
            selected,
            targets,
            thinking,
            message
        )

    pygame.quit()


if __name__ == "__main__":

    main()