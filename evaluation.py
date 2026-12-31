import chess

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0
}

def evaluate_material(board):

    score = 0

    for square in chess.SQUARES:

        piece = board.piece_at(square)

        if piece is None:
            continue

        value = PIECE_VALUES[piece.piece_type]

        if piece.color == chess.WHITE:
            score += value
        else:
            score -= value

    return score

def evaluate_center(board):

    center = [
        chess.D4,
        chess.E4,
        chess.D5,
        chess.E5
    ]

    score = 0

    for square in center:

        piece = board.piece_at(square)

        if piece is None:
            continue

        value = 20

        if piece.color == chess.WHITE:
            score += value
        else:
            score -= value

    return score

def evaluate_mobility(board):

    white_board = board.copy(stack=False)
    black_board = board.copy(stack=False)

    white_board.turn = chess.WHITE
    white_board.ep_square = None

    black_board.turn = chess.BLACK
    black_board.ep_square = None

    white_moves = len(list(white_board.legal_moves))
    black_moves = len(list(black_board.legal_moves))

    return (white_moves - black_moves) * 2

def evaluate_position(board):

    material = evaluate_material(board)

    center = evaluate_center(board)

    mobility = evaluate_mobility(board)

    return material + center + mobility

