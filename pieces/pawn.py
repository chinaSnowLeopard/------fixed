# pieces/pawn.py

def is_valid_pawn_move(chessboard, from_pos, to_pos, piece_value):
    fx, fy = from_pos
    tx, ty = to_pos

    direction = -1 if piece_value > 0 else 1 # 红兵向上走，黑卒向下走
    # 过河前不能左右走
    if (piece_value > 0 and fx > 4) or (piece_value < 0 and fx < 5):
        return tx - fx == direction and ty == fy
    else:
        # 过河后可以左右走
        return (tx - fx == direction and ty == fy) or (tx == fx and abs(ty - fy) == 1) 