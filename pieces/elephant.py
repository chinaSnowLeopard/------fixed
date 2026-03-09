# pieces/elephant.py

def is_valid_elephant_move(chessboard, from_pos, to_pos, piece_value):
    fx, fy = from_pos
    tx, ty = to_pos

    # 只能走田字格（斜走两格）
    if not (abs(fx - tx) == 2 and abs(fy - ty) == 2):
        return False
    # 不能过河
    if (piece_value > 0 and tx < 5) or (piece_value < 0 and tx > 4):
        return False
    # 别象眼
    block_x = fx + (tx - fx) // 2
    block_y = fy + (ty - fy) // 2
    return chessboard[block_x][block_y] == 0 