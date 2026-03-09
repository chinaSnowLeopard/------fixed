# rules.py

from pieces import *


def is_valid_move(chessboard, from_pos, to_pos, piece_value):
    tx, ty = to_pos

    # 不能原地不动
    if from_pos == to_pos:
        return False

    # 不能吃自己棋子
    if (piece_value > 0 and chessboard[tx][ty] > 0) or (
        piece_value < 0 and chessboard[tx][ty] < 0
    ):
        return False

    match abs(piece_value):
        case 7:
            return is_valid_general_move(chessboard, from_pos, to_pos, piece_value)
        case 6:
            return is_valid_advisor_move(chessboard, from_pos, to_pos, piece_value)
        case 1:
            return is_valid_pawn_move(chessboard, from_pos, to_pos, piece_value)
        case 3:
            return is_valid_rook_move(chessboard, from_pos, to_pos, piece_value)
        case 4:
            return is_valid_knight_move(chessboard, from_pos, to_pos, piece_value)
        case 5:
            return is_valid_elephant_move(chessboard, from_pos, to_pos, piece_value)
        case 2:
            return is_valid_cannon_move(chessboard, from_pos, to_pos, piece_value)
        case _:
            return False  # 默认情况下不允许移动


def get_valid_moves(chessboard, from_pos, piece_value):
    valid_moves = []
    for r in range(10):
        for c in range(9):
            if is_valid_move(chessboard, from_pos, (r, c), piece_value):
                valid_moves.append((r, c))
    return valid_moves
