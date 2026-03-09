# pieces/advisor.py

def is_valid_advisor_move(chessboard, from_pos, to_pos, piece_value):
    fx, fy = from_pos
    tx, ty = to_pos

    # 士和仕只能在九宫格里斜着走
    if not (abs(fx - tx) == 1 and abs(fy - ty) == 1):
        return False
    if piece_value < 0:  # 士
        return 3 <= ty <= 5 and 0 <= tx <= 2
    else:  # 仕
        return 3 <= ty <= 5 and 7 <= tx <= 9 