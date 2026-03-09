# board.py
import copy
from constants import INIT_BOARD, TABLE
from rules import get_valid_moves # 导入 get_valid_moves

class Board:
    def __init__(self):
        self.chessboard = [row[:] for row in INIT_BOARD]
        self.player = 0
        self.game_over = False
        self.winner = None
        self.last_move_piece = None
        self.history = []
        self.table = TABLE

    def reset(self):
        self.chessboard = [row[:] for row in INIT_BOARD]
        self.player = 0
        self.game_over = False
        self.winner = None
        self.last_move_piece = None
        self.history.clear()

    def save_history(self):
        # Save a deep copy of the board and player
        self.history.append((copy.deepcopy(self.chessboard), self.player, self.last_move_piece))

    def undo(self):
        if self.history:
            board, player, last_piece = self.history.pop()
            self.chessboard = board
            self.player = player
            self.last_move_piece = last_piece
            self.game_over = False
            self.winner = None

    def find_general_positions(self):
        jiang_pos = None
        shuai_pos = None
        for row in range(10):
            for col in range(9):
                if self.chessboard[row][col] == -7:
                    jiang_pos = (row, col)
                elif self.chessboard[row][col] == 7:
                    shuai_pos = (row, col)
        return jiang_pos, shuai_pos

    def generals_face_to_face(self):
        jiang_pos, shuai_pos = self.find_general_positions()
        if jiang_pos is None or shuai_pos is None:
            return False, None
        j_row, j_col = jiang_pos
        s_row, s_col = shuai_pos
        if j_col != s_col:
            return False, None
        min_row = min(j_row, s_row)
        max_row = max(j_row, s_row)
        for row in range(min_row + 1, max_row):
            if self.chessboard[row][j_col] != 0:
                return False, None
        # 谁动的谁输
        if self.last_move_piece == 7:
            return True, "jiang"
        elif self.last_move_piece == -7:
            return True, "shuai"
        else:
            return True, None

    def can_cross_river(self, player_side):
        """判断指定一方是否还有能过河的棋子"""
        for r in range(10):
            for c in range(9):
                piece_value = self.chessboard[r][c]
                if player_side == 0: # 红方
                    if piece_value > 0: # 红方棋子
                        valid_moves = get_valid_moves(self.chessboard, (r, c), piece_value)
                        for move_r, move_c in valid_moves:
                            if move_r < 5: # 红方棋子能移动到对方半场
                                return True
                else: # 黑方
                    if piece_value < 0: # 黑方棋子
                        valid_moves = get_valid_moves(self.chessboard, (r, c), piece_value)
                        for move_r, move_c in valid_moves:
                            if move_r > 4: # 黑方棋子能移动到对方半场
                                return True
        return False

    def check_win(self):
        # 检查将/帅是否被吃
        jiang_pos, shuai_pos = self.find_general_positions()
        if jiang_pos is None:
            self.game_over = True
            self.winner = "红方"
        elif shuai_pos is None:
            self.game_over = True
            self.winner = "黑方"
        else:
            # 检查是否将帅照面
            face, loser = self.generals_face_to_face()
            if face:
                self.game_over = True
                if loser == "jiang":
                    self.winner = "红方"
                elif loser == "shuai":
                    self.winner = "黑方"
                else:
                    self.winner = "平局"
            else:
                # 平局判断 - 双方都没有棋子可以过河
                red_can_cross = self.can_cross_river(0) # 检查红方
                black_can_cross = self.can_cross_river(1) # 检查黑方

                if not red_can_cross and not black_can_cross:
                    self.game_over = True
                    self.winner = "平局"

    def move_piece(self, from_pos, to_pos, piece_value):
        eaten_piece_value = self.chessboard[to_pos[0]][to_pos[1]] # 记录被吃棋子的值
        self.save_history()
        self.last_move_piece = piece_value
        self.chessboard[from_pos[0]][from_pos[1]] = 0
        self.chessboard[to_pos[0]][to_pos[1]] = piece_value
        self.player = 1 - self.player
        self.check_win()
        return eaten_piece_value # 返回被吃棋子的值 