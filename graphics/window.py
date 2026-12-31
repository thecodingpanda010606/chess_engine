import pygame
import chess

from config import *


class ChessWindow:

    def __init__(self):

        pygame.init()

        self.screen = pygame.display.set_mode(
            (WIDTH, HEIGHT)
        )

        pygame.display.set_caption(
            "Logic Chess Engine"
        )

        self.piece_font = pygame.font.SysFont(
            "dejavusans", 65
        )

        self.font = pygame.font.SysFont(
            "arial", 19
        )

        self.small_font = pygame.font.SysFont(
            "arial", 15
        )

        self.title_font = pygame.font.SysFont(
            "arial", 23, bold=True
        )

        self.clock = pygame.time.Clock()

    def draw_text(
        self,
        text,
        x,
        y,
        color=TEXT,
        font=None
    ):

        if font is None:
            font = self.font

        surface = font.render(
            str(text),
            True,
            color
        )

        self.screen.blit(surface, (x, y))

    def draw_board(
        self,
        board,
        selected=None,
        targets=None
    ):

        targets = targets or []

        for row in range(8):

            for col in range(8):

                x = BOARD_X + col * SQUARE_SIZE
                y = BOARD_Y + row * SQUARE_SIZE

                square = chess.square(
                    col,
                    7 - row
                )

                color = (
                    WHITE_SQUARE
                    if (row + col) % 2 == 0
                    else BLACK_SQUARE
                )

                pygame.draw.rect(
                    self.screen,
                    color,
                    (
                        x,
                        y,
                        SQUARE_SIZE,
                        SQUARE_SIZE
                    )
                )

                if square == selected:

                    pygame.draw.rect(
                        self.screen,
                        HIGHLIGHT,
                        (x, y, SQUARE_SIZE, SQUARE_SIZE),
                        5
                    )

                if square in targets:

                    pygame.draw.circle(
                        self.screen,
                        (40, 100, 40),
                        (
                            x + SQUARE_SIZE // 2,
                            y + SQUARE_SIZE // 2
                        ),
                        11
                    )

                piece = board.piece_at(square)

                if piece:

                    symbol = piece.unicode_symbol()

                    text = self.piece_font.render(
                        symbol,
                        True,
                        (20, 20, 20)
                    )

                    rect = text.get_rect(
                        center=(
                            x + SQUARE_SIZE // 2,
                            y + SQUARE_SIZE // 2
                        )
                    )

                    self.screen.blit(text, rect)

                if col == 0:

                    self.draw_text(
                        8 - row,
                        x + 3,
                        y + 2,
                        (40, 40, 40),
                        self.small_font
                    )

                if row == 7:

                    self.draw_text(
                        chess.FILE_NAMES[col],
                        x + SQUARE_SIZE - 13,
                        y + SQUARE_SIZE - 19,
                        (40, 40, 40),
                        self.small_font
                    )

    def draw_evaluation(self, stats):

        x = PANEL_X
        y = 390

        self.draw_text(
            "POSITION EVALUATION",
            x,
            y,
            GREEN,
            self.title_font
        )

        score = stats.get("score", 0)

        perspective = stats.get(
            "perspective",
            chess.WHITE
        )

        white_score = (
            score if perspective == chess.WHITE
            else -score
        )

        # Prevent extreme values from dominating the bar.

        normalized = max(
            -1000,
            min(1000, white_score)
        )

        white_fraction = (
            1 + normalized / 1000
        ) / 2

        bar_x = x
        bar_y = y + 40
        bar_width = 270
        bar_height = 20

        pygame.draw.rect(
            self.screen,
            (30, 30, 30),
            (bar_x, bar_y, bar_width, bar_height)
        )

        pygame.draw.rect(
            self.screen,
            (235, 235, 235),
            (
                bar_x,
                bar_y,
                int(bar_width * white_fraction),
                bar_height
            )
        )

        score_text = (
            f"{white_score / 100:+.2f}"
        )

        self.draw_text(
            "White",
            x,
            bar_y + 27,
            MUTED,
            self.small_font
        )

        self.draw_text(
            "Black",
            x + 230,
            bar_y + 27,
            MUTED,
            self.small_font
        )

        self.draw_text(
            "White-perspective score: "
            + score_text,
            x,
            bar_y + 52,
            TEXT,
            self.small_font
        )

    def draw_thinking_panel(
        self,
        stats,
        thinking,
        message
    ):

        x = PANEL_X

        self.draw_text(
            "ENGINE ANALYSIS",
            x,
            25,
            GREEN,
            self.title_font
        )

        pygame.draw.line(
            self.screen,
            (75, 85, 100),
            (x, 60),
            (x + PANEL_WIDTH, 60),
            2
        )

        self.draw_text(
            "STATUS",
            x,
            80,
            MUTED,
            self.small_font
        )

        status = (
            "SEARCHING..."
            if thinking
            else message
        )

        self.draw_text(
            status,
            x,
            105,
            GREEN if thinking else TEXT
        )

        labels = [
            ("Search depth", "depth"),
            ("Nodes examined", "nodes"),
            ("Thinking time", "time"),
            ("Nodes / second", "nps"),
            ("Best move", "best_move")
        ]

        y = 155

        for label, key in labels:

            value = stats.get(key, "-")

            if key == "time":
                value = f"{value:.3f} sec"

            elif key == "nps":
                value = f"{value:,.0f}"

            elif key == "nodes":
                value = f"{value:,}"

            self.draw_text(
                label,
                x,
                y,
                MUTED,
                self.small_font
            )

            self.draw_text(
                value,
                x + 145,
                y,
                TEXT,
                self.small_font
            )

            y += 33

        self.draw_evaluation(stats)

        self.draw_text(
            "PRINCIPAL VARIATION",
            x,
            520,
            GREEN,
            self.title_font
        )

        pv = stats.get("pv", [])

        pv_text = " ".join(
            move.uci() for move in pv
        )

        if not pv_text:
            pv_text = "Waiting for analysis..."

        words = pv_text.split()

        lines = []

        current = ""

        for word in words:

            if len(current) + len(word) > 32:

                lines.append(current)

                current = word

            else:

                current = (
                    current + " " + word
                ).strip()

        if current:
            lines.append(current)

        for index, line in enumerate(lines[:3]):

            self.draw_text(
                line,
                x,
                555 + index * 23,
                TEXT,
                self.small_font
            )

        self.draw_text(
            "R = Restart | U = Undo | ESC = Exit",
            x,
            640,
            MUTED,
            self.small_font
        )

    def draw(
        self,
        board,
        stats,
        selected,
        targets,
        thinking,
        message
    ):

        self.screen.fill(BACKGROUND)

        self.draw_board(
            board,
            selected,
            targets
        )

        self.draw_thinking_panel(
            stats,
            thinking,
            message
        )

        pygame.display.flip()

        self.clock.tick(FPS)