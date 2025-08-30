import math
import random
import sys

import numpy as np
import pygame
from scipy.stats import binom

# --- 定数 ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 700
BACKGROUND_COLOR = (240, 240, 240)
PIN_COLOR = (100, 100, 100)
BALL_COLOR = (50, 100, 200)
BIN_COLOR = (150, 150, 150)
TEXT_COLOR = (10, 10, 10)
BUTTON_COLOR = (0, 120, 215)
BUTTON_HOVER_COLOR = (0, 100, 185)
BUTTON_TEXT_COLOR = (255, 255, 255)
SLIDER_BG_COLOR = (200, 200, 200)
SLIDER_KNOB_COLOR = (0, 120, 215)

# --- 物理設定 ---
GRAVITY = 0.1
BOUNCE_DAMPING = 0.7  # 跳ね返り時のエネルギー損失


class Ball:
    """ボールオブジェクトを管理するクラス"""

    def __init__(self, x: float, y: float, radius: int = 5):
        self.x = x
        self.y = y
        self.radius = radius
        self.vx = random.uniform(-0.5, 0.5)
        self.vy = 0

    def update(self):
        """ボールの位置を更新"""
        self.vy += GRAVITY
        self.x += self.vx
        self.y += self.vy

    def draw(self, screen: pygame.Surface):
        """ボールを描画"""
        pygame.draw.circle(
            screen, BALL_COLOR, (int(self.x), int(self.y)), self.radius
        )


class Slider:
    """設定画面用のスライダークラス"""

    def __init__(
        self, x: int, y: int, w: int, h: int, min_val: int, max_val: int, initial_val: int
    ):
        self.rect = pygame.Rect(x, y, w, h)
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial_val
        self.knob_rect = pygame.Rect(
            x + (initial_val - min_val) / (max_val - min_val) * w - h // 2,
            y - h // 4,
            h,
            h * 1.5,
        )
        self.dragging = False

    def handle_event(self, event: pygame.event.Event):
        """マウスイベントを処理"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.knob_rect.collidepoint(event.pos):
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.knob_rect.centerx = max(
                self.rect.left, min(event.pos[0], self.rect.right)
            )
            # 値を更新
            self.val = self.min_val + (
                (self.knob_rect.centerx - self.rect.left)
                / self.rect.width
                * (self.max_val - self.min_val)
            )

    def draw(self, screen: pygame.Surface, label: str, font: pygame.font.Font):
        """スライダーとラベルを描画"""
        # バー
        pygame.draw.rect(screen, SLIDER_BG_COLOR, self.rect, border_radius=5)
        # ノブ
        pygame.draw.rect(
            screen, SLIDER_KNOB_COLOR, self.knob_rect, border_radius=5
        )
        # ラベル
        label_surface = font.render(f"{label}: {int(self.val)}", True, TEXT_COLOR)
        screen.blit(label_surface, (self.rect.x, self.rect.y - 25))


class Button:
    """シンプルなボタンクラス"""

    def __init__(self, x: int, y: int, w: int, h: int, text: str):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.is_hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        """マウスクリックを検知"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        """ボタンを描画"""
        self.is_hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        color = BUTTON_HOVER_COLOR if self.is_hovered else BUTTON_COLOR
        pygame.draw.rect(screen, color, self.rect, border_radius=8)

        text_surface = font.render(self.text, True, BUTTON_TEXT_COLOR)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class GaltonBoard:
    """ガルトンボードシミュレーターのメインクラス"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Galton Board Simulator")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.title_font = pygame.font.Font(None, 48)

        self.game_state = "settings"  # "settings", "running", "finished"
        self.rows = 12
        self.num_balls = 500
        self.setup_ui()
        self.reset_simulation()

    def setup_ui(self):
        """設定画面のUI要素を初期化"""
        self.rows_slider = Slider(250, 200, 300, 10, 4, 20, self.rows)
        self.balls_slider = Slider(250, 300, 300, 10, 100, 5000, self.num_balls)
        self.start_button = Button(300, 400, 200, 50, "Start Simulation")

    def reset_simulation(self):
        """シミュレーションの状態をリセット"""
        self.rows = int(self.rows_slider.val)
        self.num_balls = int(self.balls_slider.val)
        self.pins = self._calculate_pin_positions()
        self.bins = [0] * (self.rows + 1)
        self.balls: list[Ball] = []
        self.balls_in_bins = 0
        self.ball_spawn_timer = 0

    def _calculate_pin_positions(self) -> list[tuple[int, int]]:
        """ピンの座標を計算"""
        pins = []
        pin_radius = 5
        h_spacing = 40
        v_spacing = 35
        start_x = SCREEN_WIDTH // 2
        start_y = 150

        for row in range(self.rows):
            y = start_y + row * v_spacing
            num_pins_in_row = row + 1
            row_width = (num_pins_in_row - 1) * h_spacing
            for i in range(num_pins_in_row):
                x = (start_x - row_width // 2) + i * h_spacing
                pins.append((x, y))
        return pins

    def run(self):
        """メインループ"""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if self.game_state == "settings":
                    self.rows_slider.handle_event(event)
                    self.balls_slider.handle_event(event)
                    if self.start_button.handle_event(event):
                        self.game_state = "running"
                        self.reset_simulation()

            self.screen.fill(BACKGROUND_COLOR)

            if self.game_state == "settings":
                self.draw_settings()
            elif self.game_state in ["running", "finished"]:
                self.update_simulation()
                self.draw_board()
                self.draw_histogram()
                if self.game_state == "finished":
                    self.draw_finished_text()


            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

    def update_simulation(self):
        """シミュレーションの状態を更新"""
        if self.game_state != "running":
            return

        # ボールを生成
        self.ball_spawn_timer += 1
        if len(self.balls) < self.num_balls and self.ball_spawn_timer > 5:
            self.balls.append(Ball(SCREEN_WIDTH // 2, 50))
            self.ball_spawn_timer = 0

        # ボールを更新
        for ball in self.balls[:]:
            ball.update()

            # ピンとの衝突判定
            for pin_x, pin_y in self.pins:
                dist = math.hypot(ball.x - pin_x, ball.y - pin_y)
                if dist < ball.radius + 5:  # 5はピンの半径
                    # 反射ベクトルを計算
                    angle = math.atan2(ball.y - pin_y, ball.x - pin_x)
                    ball.vx = math.cos(angle) * abs(ball.vx) * BOUNCE_DAMPING
                    ball.vy = math.sin(angle) * 2 # 少し上に跳ねる
                    # 左右どちらかにランダム性を加える
                    ball.vx += random.uniform(-0.5, 0.5)


            # ビンに入るか判定
            bottom_y = SCREEN_HEIGHT - 150
            if ball.y > bottom_y:
                bin_width = 40
                start_x = (SCREEN_WIDTH - (self.rows + 1) * bin_width) // 2
                bin_index = int((ball.x - start_x) / bin_width)

                if 0 <= bin_index < len(self.bins):
                    self.bins[bin_index] += 1
                    self.balls.remove(ball)
                    self.balls_in_bins += 1

        if self.balls_in_bins >= self.num_balls:
            self.game_state = "finished"


    def draw_board(self):
        """ピンとボールを描画"""
        for pin_x, pin_y in self.pins:
            pygame.draw.circle(self.screen, PIN_COLOR, (pin_x, pin_y), 5)
        for ball in self.balls:
            ball.draw(self.screen)

    def draw_histogram(self):
        """ビンのヒストグラムを描画"""
        bin_width = 40
        max_bin_height = 100
        total_balls = sum(self.bins)
        if total_balls == 0:
            return

        max_val = max(self.bins) if max(self.bins) > 0 else 1
        
        start_x = (SCREEN_WIDTH - (self.rows + 1) * bin_width) // 2
        bottom_y = SCREEN_HEIGHT - 20

        # 分割線
        for i in range(self.rows + 2):
            x = start_x + i * bin_width
            pygame.draw.line(self.screen, BIN_COLOR, (x, bottom_y), (x, bottom_y - max_bin_height - 10), 2)

        # バー
        for i, count in enumerate(self.bins):
            height = (count / max_val) * max_bin_height
            rect = pygame.Rect(start_x + i * bin_width, bottom_y - height, bin_width, height)
            pygame.draw.rect(self.screen, BALL_COLOR, rect)

    def draw_settings(self):
        """設定画面を描画"""
        title_surface = self.title_font.render("Galton Board Settings", True, TEXT_COLOR)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_surface, title_rect)

        self.rows_slider.draw(self.screen, "Rows", self.font)
        self.balls_slider.draw(self.screen, "Number of Balls", self.font)
        self.start_button.draw(self.screen, self.font)

    def draw_finished_text(self):
        """完了メッセージを描画"""
        text_surface = self.title_font.render("Simulation Finished!", True, (200, 50, 50))
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(text_surface, text_rect)


if __name__ == "__main__":
    board = GaltonBoard()
    board.run()