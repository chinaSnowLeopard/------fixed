# pieces/knight.py

def is_valid_knight_move(chessboard, from_pos, to_pos, piece_value):
    fx, fy = from_pos
    tx, ty = to_pos

    dx = tx - fx
    dy = ty - fy
    if not (
        (abs(dx) == 2 and abs(dy) == 1)
        or (abs(dx) == 1 and abs(dy) == 2)
    ):
        return False
    # 蹩马腿
    if abs(dx) == 2:
        block_x = fx + dx // 2
        block_y = fy
    else:
        block_x = fx
        block_y = fy + dy // 2
    return chessboard[block_x][block_y] == 0 