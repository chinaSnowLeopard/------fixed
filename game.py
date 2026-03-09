import pygame
import os
from constants import *
from board import Board
from rules import is_valid_move, get_valid_moves
import sys
import json


class Game:
    def __init__(self):
        pygame.init()
        pygame.font.init()

        pygame.display.set_caption("中国象棋")
        self.screen = pygame.display.set_mode((WEIGHT, HEIGHT))

        self.board = Board()
        self.font_regular = pygame.font.Font("font/行楷酒体.ttf", RADIUS)  # 用于棋子
        self.font_large = pygame.font.Font("font/行楷.ttf", 40)  # 用于结束语
        self.font_stats = pygame.font.Font("font/Aa老街招牌体.ttf", 24)  # 新增：用于统计面板，使用默认字体，大小为24

        self.possible_moves = []
        self.animating_piece = None
        self.animation_start_pos = None
        self.animation_end_pos = None
        self.animation_start_time = 0
        self.animation_duration = 200  # 动画持续时间（毫秒）
        self.animating_current_pos = None

        self.cell_size = SIZE

        self.selected_piece = None  # (row, col) 选中的棋子
        self.last_move_pos = None  # (row, col) 上一步落子位置
        self.eaten_piece_during_animation = None  # 新增：动画过程中被吃的棋子

        # 统计数据
        self.red_eaten_pieces = []  # 被黑方吃掉的红方棋子
        self.black_eaten_pieces = []  # 被红方吃掉的黑方棋子
        self.red_wins = 0
        self.black_wins = 0
        self.draws = 0
        self.total_games = 0
        self.stats_file = "game_stats.json"
        self.load_stats()

    def load_stats(self):
        if os.path.exists(self.stats_file):
            with open(self.stats_file, "r") as f:
                stats = json.load(f)
                self.red_wins = stats.get("red_wins", 0)
                self.black_wins = stats.get("black_wins", 0)
                self.draws = stats.get("draws", 0)
                self.total_games = stats.get("total_games", 0)

    def save_stats(self):
        stats = {
            "red_wins": self.red_wins,
            "black_wins": self.black_wins,
            "draws": self.draws,
            "total_games": self.total_games,
        }
        with open(self.stats_file, "w") as f:
            json.dump(stats, f, indent=4)

    def reset(self):
        self.board.reset()
        self.possible_moves.clear()
        self.selected_piece = None
        self.last_move_pos = None
        self.red_eaten_pieces.clear()  # 清空被吃棋子列表
        self.black_eaten_pieces.clear()  # 清空被吃棋子列表

    def event(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.reset()
                elif event.key == pygame.K_BACKSPACE:
                    self.board.undo()
                    self.selected_piece = None
                    self.possible_moves.clear()
                    self.last_move_pos = None
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 3:  # 右键
                    self.selected_piece = None
                    self.possible_moves.clear()
                    return
                elif event.button == 1:  # 左键
                    if self.board.game_over or self.animating_piece is not None:
                        return
                    self.handle_mouse_event(event.pos)

    def pixel_to_board(self, pos):
        x, y = pos
        col = round((x - BOARD_LEFT_OFFSET - START) / SIZE)
        row = round((y - START) / SIZE)
        return row, col

    def board_to_pixel(self, pos):
        row, col = pos
        x = BOARD_LEFT_OFFSET + START + SIZE * col - HALF_SIZE
        y = START + SIZE * row - HALF_SIZE
        return x, y

    def is_own_piece(self, row, col):
        piece_value = self.board.chessboard[row][col]
        if self.board.player == 0:  # 红方
            return piece_value > 0
        else:  # 黑方
            return piece_value < 0

    def handle_mouse_event(self, pos):
        row, col = self.pixel_to_board(pos)

        if not (0 <= row < 10 and 0 <= col < 9):
            self.selected_piece = None
            self.possible_moves.clear()
            return

        current_piece_value = self.board.chessboard[row][col]

        if self.selected_piece is None:  # 第一次点击，尝试选中棋子
            if current_piece_value != 0 and self.is_own_piece(row, col):
                self.selected_piece = (row, col)
                self.possible_moves = get_valid_moves(self.board.chessboard, (row, col), current_piece_value)
            else:
                self.possible_moves.clear()

        else:  # 已经选中棋子，尝试移动或取消选择
            from_pos = self.selected_piece
            to_pos = (row, col)
            piece_value = self.board.chessboard[from_pos[0]][from_pos[1]]

            # 如果点击的是已选中的棋子，则取消选择
            if from_pos == to_pos:
                self.selected_piece = None
                self.possible_moves.clear()
                return

            # 如果点击的是己方其他棋子，则切换选择
            if current_piece_value != 0 and self.is_own_piece(row, col):
                self.selected_piece = (row, col)
                self.possible_moves = get_valid_moves(self.board.chessboard, (row, col), current_piece_value)
                return

            # 尝试移动
            if is_valid_move(self.board.chessboard, from_pos, to_pos, piece_value):
                self.animating_piece = piece_value
                self.animation_start_pos = from_pos
                self.animation_end_pos = to_pos
                self.animation_start_time = pygame.time.get_ticks()

                # 在动画开始时初始化 animating_current_pos，确保第一帧绘制
                start_x = BOARD_LEFT_OFFSET + START + SIZE * self.animation_start_pos[1]
                start_y = START + SIZE * self.animation_start_pos[0]
                self.animating_current_pos = (start_x, start_y)

            self.selected_piece = None
            self.possible_moves.clear()

    def draw_chess_pieces(self, screen):
        for row in range(10):
            for col in range(9):
                if self.animating_piece is not None and (row, col) == self.animation_start_pos:
                    continue
                if self.board.chessboard[row][col] != 0:
                    text = self.board.table[self.board.chessboard[row][col]]
                    color = ["red", "black"][self.board.chessboard[row][col] < 0]
                    center = (
                        BOARD_LEFT_OFFSET + START + SIZE * col,
                        START + SIZE * row,
                    )

                    pygame.draw.circle(
                        screen,
                        color="white",
                        center=center,
                        radius=RADIUS,
                    )
                    pygame.draw.circle(
                        screen,
                        color=color,
                        center=center,
                        radius=RADIUS,
                        width=2,
                    )
                    text_surface = self.font_regular.render(
                        text, True, color
                    )
                    text_rect = text_surface.get_rect()
                    text_rect.center = center
                    screen.blit(text_surface, text_rect)

    def tooltip(self, screen):
        x, y = pygame.mouse.get_pos()
        col = round((x - BOARD_LEFT_OFFSET - START) / SIZE)
        row = round((y - START) / SIZE)

        if not (0 <= row < 10 and 0 <= col < 9):
            return

        tooltip_x = BOARD_LEFT_OFFSET + START + SIZE * col - HALF_SIZE
        tooltip_y = START + SIZE * row - HALF_SIZE

        pygame.draw.rect(
            screen,
            "cyan",
            [tooltip_x, tooltip_y, SIZE, SIZE],
            2,
        )

    def draw_rect(self, screen, pos, color, width=3):
        # pos: (row, col)
        x, y = self.board_to_pixel(pos)
        rect = pygame.Rect(x, y, SIZE, SIZE)
        pygame.draw.rect(screen, color, rect, width)

    def draw_board(self, screen):
        screen.fill((160, 82, 45))  # 整个游戏窗口的背景改为木色
        pygame.draw.rect(
            screen,
            rect=pygame.Rect(
                30,
                35,
                SIZE * 8 + 18,
                SIZE * 9 + 20,
            ),
            color='black'
        )
        # 绘制棋盘区域背景，调整为覆盖整个棋盘区域，包括边框
        pygame.draw.rect(
            screen,
            rect=pygame.Rect(
                BOARD_LEFT_OFFSET + START - 2,
                START - 2,
                SIZE * 8 + 7,
                SIZE * 9 + 7,
            ),
            color="gold",  # 棋盘背景色改回金色
        )

        for x in range(9):
            # 绘制上半部分的竖线 (y=0 到 y=4)
            pygame.draw.line(
                screen,
                color="black",
                width=[2, 4][x == 0 or x == 8],
                start_pos=(BOARD_LEFT_OFFSET + START + SIZE * x, START),
                end_pos=(BOARD_LEFT_OFFSET + START + SIZE * x, START + SIZE * 4),
            )
            # 绘制下半部分的竖线 (y=5 到 y=9)
            pygame.draw.line(
                screen,
                color="black",
                width=[2, 4][x == 0 or x == 8],
                start_pos=(BOARD_LEFT_OFFSET + START + SIZE * x, START + SIZE * 5),
                end_pos=(BOARD_LEFT_OFFSET + START + SIZE * x, START + SIZE * 9),
            )

        for y in range(10):
            # 恢复绘制楚河汉界的横线
            pygame.draw.line(
                screen,
                color="black",
                width=[2, 4][y == 0 or y == 9],
                start_pos=(BOARD_LEFT_OFFSET + START, START + SIZE * y),
                end_pos=(BOARD_LEFT_OFFSET + START + SIZE * 8, START + SIZE * y),
            )

        # 绘制楚河汉界文字
        river_text = self.font_large.render("楚河                  汉界", True, "black")
        river_text_rect = river_text.get_rect(center=(BOARD_LEFT_OFFSET + START + SIZE * 4, START + SIZE * 4.5))
        screen.blit(river_text, river_text_rect)

        for (x1, y1), (x2, y2) in [
            # Top palace
            ((3, 0), (5, 2)),
            ((5, 0), (3, 2)),
            # Bottom palace
            ((3, 7), (5, 9)),
            ((5, 7), (3, 9)),
        ]:
            pygame.draw.line(
                screen,
                color="black",
                width=2,
                start_pos=(BOARD_LEFT_OFFSET + START + SIZE * x1, START + SIZE * y1),
                end_pos=(BOARD_LEFT_OFFSET + START + SIZE * x2, START + SIZE * y2),
            )

        # 绘制棋子 (除了正在动画中的棋子和选中棋子)
        self.draw_chess_pieces(screen)
        # 绘制鼠标悬停提示
        self.tooltip(screen)

        # 绘制可能的移动位置提示
        for r, c in self.possible_moves:
            center = (
                BOARD_LEFT_OFFSET + START + SIZE * c,
                START + SIZE * r,
            )
            target_piece_value = self.board.chessboard[r][c]
            color = (0, 255, 0, 100) if target_piece_value == 0 else (0, 0, 255, 100)

            pygame.draw.circle(
                screen,
                color=color,
                center=center,
                radius=RADIUS / 4,
            )

        # 绘制蓝色边框（选中棋子）
        if self.selected_piece:
            self.draw_rect(screen, self.selected_piece, color=(0, 0, 255), width=3)

        # 绘制红色边框（上一步落子位置，始终保留）
        if self.last_move_pos:
            self.draw_rect(screen, self.last_move_pos, color=(255, 0, 0), width=3)

        # 绘制右侧统计面板
        panel_x = BOARD_LEFT_OFFSET + START + SIZE * 8 + RADIUS + 10  # 棋盘最右侧棋子边缘（包括半径） + 10像素间距
        panel_width = PANEL_WIDTH  # 使用常量定义的面板宽度
        panel_y = 0
        panel_height = HEIGHT
        pygame.draw.rect(screen, "black", (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.line(screen, "white", (panel_x, 0), (panel_x, HEIGHT), 3)

        # 显示已吃棋子 (红方)
        eaten_piece_start_x = panel_x + 30  # 棋子网格的起始X偏移量
        eaten_piece_start_y_red = 30  # 红方棋子网格的起始Y偏移量
        eaten_piece_spacing = RADIUS * 2 + 10  # 棋子单元格间距

        for i, piece_value in enumerate(self.red_eaten_pieces):
            col = i % 4
            row = i // 4

            center_x = eaten_piece_start_x + col * eaten_piece_spacing
            center_y = eaten_piece_start_y_red + row * eaten_piece_spacing

            text = self.board.table[piece_value]
            color = "red"

            # 绘制棋子文字 (纯汉字，使用统计字体)
            eaten_text = self.font_stats.render(text, True, color)  # 使用 font_stats 字体
            eaten_text_rect = eaten_text.get_rect(center=(center_x, center_y))
            screen.blit(eaten_text, eaten_text_rect)

        # 显示已吃棋子 (黑方)
        num_red_rows = (len(self.red_eaten_pieces) + 3) // 4 if len(self.red_eaten_pieces) > 0 else 0
        eaten_piece_start_y_black = eaten_piece_start_y_red + num_red_rows * eaten_piece_spacing + 50  # 50像素的间距

        for i, piece_value in enumerate(self.black_eaten_pieces):
            col = i % 4
            row = i // 4

            center_x = eaten_piece_start_x + col * eaten_piece_spacing
            center_y = eaten_piece_start_y_black + row * eaten_piece_spacing

            text = self.board.table[-piece_value]
            color = "white"  # 黑方棋子文字颜色为白色

            # 绘制棋子文字 (纯汉字，使用统计字体)
            eaten_text = self.font_stats.render(text, True, color)
            eaten_text_rect = eaten_text.get_rect(center=(center_x, center_y))
            screen.blit(eaten_text, eaten_text_rect)

        # 显示胜负率
        win_rate_y = HEIGHT - 120

        red_win_rate = (self.red_wins / self.total_games * 100) if self.total_games > 0 else 0
        black_win_rate = (self.black_wins / self.total_games * 100) if self.total_games > 0 else 0
        draw_rate = (self.draws / self.total_games * 100) if self.total_games > 0 else 0

        red_text = self.font_stats.render(f"红方胜率: {red_win_rate:.1f}%", True, "red")
        black_text = self.font_stats.render(f"黑方胜率: {black_win_rate:.1f}%", True, "white")
        draw_text = self.font_stats.render(f"平局率: {draw_rate:.1f}%", True, "gray")

        screen.blit(red_text, (panel_x + 30, win_rate_y))
        screen.blit(black_text, (panel_x + 30, win_rate_y + 40))
        screen.blit(draw_text, (panel_x + 30, win_rate_y + 80))

        # 显示胜负信息
        if self.board.game_over:
            msg = ""
            if self.board.winner == "平局":
                msg = "游戏结束，平局！ 按空格重新开始"
            else:
                msg = f"游戏结束，{self.board.winner}胜！ 按空格重新开始"

            text_surface = self.font_large.render(msg, True, "red")
            rect = text_surface.get_rect(center=(BOARD_LEFT_OFFSET + (SIZE * 8 + 4) / 2 + (START - 2), HEIGHT // 2))
            screen.blit(text_surface, rect)
 
        # 绘制移动中的棋子
        if self.animating_piece is not None and self.animating_current_pos is not None:
            text = self.board.table[self.animating_piece]
            color = ["red", "black"][self.animating_piece < 0]

            pygame.draw.circle(
                screen,
                color="white",
                center=self.animating_current_pos,
                radius=RADIUS,
            )
            pygame.draw.circle(
                screen,
                color=color,
                center=self.animating_current_pos,
                radius=RADIUS,
                width=2,
            )
            animated_text = self.font_regular.render(
                text, True, color
            )
            animated_text_rect = animated_text.get_rect()
            animated_text_rect.center = self.animating_current_pos
            screen.blit(animated_text, animated_text_rect)

    def update_animation(self):
        if self.animating_piece is not None:
            current_time = pygame.time.get_ticks()
            elapsed_time = current_time - self.animation_start_time #  计算已经过去的时间

            if elapsed_time < self.animation_duration:
                # 计算当前动画位置
                progress = elapsed_time / self.animation_duration
                start_x, start_y = (BOARD_LEFT_OFFSET + START + SIZE * self.animation_start_pos[1],
                                    START + SIZE * self.animation_start_pos[0])
                end_x, end_y = (BOARD_LEFT_OFFSET + START + SIZE * self.animation_end_pos[1],
                                START + SIZE * self.animation_end_pos[0])

                current_x = start_x + (end_x - start_x) * progress
                current_y = start_y + (end_y - start_y) * progress

                self.animating_current_pos = (current_x, current_y)

            else:
                # 动画完成，更新棋盘状态
                eaten_piece_value = self.board.move_piece(self.animation_start_pos, self.animation_end_pos,
                                                            self.animating_piece)

                # 更新被吃棋子列表
                if eaten_piece_value != 0:
                    if self.animating_piece > 0:  # 红方吃掉了黑方棋子
                        self.black_eaten_pieces.append(abs(eaten_piece_value))
                    else:  # 黑方吃掉了红方棋子
                        self.red_eaten_pieces.append(abs(eaten_piece_value))

                self.last_move_pos = self.animation_end_pos
                self.animating_piece = None
                self.animation_start_pos = None
                self.animation_end_pos = None
                self.animation_start_time = 0
                self.animating_current_pos = None
                self.selected_piece = None
                self.possible_moves.clear()

                # 更新胜负统计
                if self.board.game_over:
                    self.total_games += 1
                    if self.board.winner == "红方":
                        self.red_wins += 1
                    elif self.board.winner == "黑方":
                        self.black_wins += 1
                    elif self.board.winner == "平局":
                        self.draws += 1
                    self.save_stats()

    def run(self):
        while True:
            self.event()
            self.draw_board(self.screen)
            self.update_animation()
            pygame.display.flip()
