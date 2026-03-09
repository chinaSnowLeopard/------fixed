# pieces/general.py

def is_valid_general_move(chessboard, from_pos, to_pos, piece_value):
    fx, fy = from_pos
    tx, ty = to_pos

    # 将和帅不能斜着走，且只能在九宫格内
    if abs(fx - tx) + abs(fy - ty) != 1:
        return False
    if piece_value < 0:  # 将
        return 3 <= ty <= 5 and 0 <= tx <= 2
    else:  # 帅
        return 3 <= ty <= 5 and 7 <= tx <= 9 