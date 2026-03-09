# pieces/cannon.py

def is_valid_cannon_move(chessboard, from_pos, to_pos, piece_value):
    fx, fy = from_pos
    tx, ty = to_pos

    if not (fx == tx or fy == ty):
        return False
    count = 0
    if fx == tx:
        step = 1 if ty > fy else -1
        for y in range(fy + step, ty, step):
            if chessboard[fx][y] != 0:
                count += 1
    else:
        step = 1 if tx > fx else -1
        for x in range(fx + step, tx, step):
            if chessboard[x][fy] != 0:
                count += 1
    if chessboard[tx][ty] == 0:
        return count == 0
    else:
        return count == 1 