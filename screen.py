# screen.py

import pygame
import time

from _helpers import *
from _config import (
    SCREEN_INIT_RECT,
    SCREEN_PILLAR_INIT_RECT,
    SCREEN_PILLAR_TARGET,
    PILLAR_NUM_COLUMN, 
    PILLAR_NUM_ROW, 
    GRID_SQUARE_SIZE, 
    GRID_SQUARE_SPACING, 
    GRID_SQUARE_COLOR,
    PILLAR_RECT_BODY,
    PILLAR_RECT_BOTTOM,
    PILLAR_RECT_IMAGE,
    PILLAR_RECT_SURFACE,
    PILLAR_RECT_TOP,
    GAME_SCALE,
    PILLAR_SPACING,
    PILLAR_NUM_COLUMN,
    PILLAR_NUM_ROW,
    MENU_ANTIALIASING,
    HUD_COLOR_LABEL,
    HUD_COLOR_VALUE,
    HUD_SPACING
)
from _globals import globals


class HUD:
    """
    Heads-Up Display: shows run time and stats in the top left.
    """

    def __init__(self):
        """
        
        """
        self.text_small = pygame.font.Font("assets/editundo.ttf", 18)
        self.text_medium = pygame.font.Font("assets/editundo.ttf", 24)
        self.text_large = pygame.font.Font("assets/editundo.ttf", 72)

    def update(self, events):
        """
        
        """
        pass

    def render(self, surface):
        """
        
        """
        self._render_stats(surface, "human")
        self._render_stats(surface, "model", text_align="right")

    def _render_stats(self, surface, player: str, line_start=8, text_align="left"):
        """
        Generic stat rendering utility for HUD.
        """
        round_num = len(globals.round_stats[player]["times"]) + 1
        time_elapsed = time.time() - globals.round_stats[player]["start"]
        times = globals.round_stats[player]["times"] or []
        time_min = min(times) if times else 0.0
        time_max = max(times) if times else 0.0
        time_avg = (sum(times) / len(times)) if times else 0.0

        rows = [
            [ # Title (player/model)
                self.text_medium.render(f"-{player.capitalize()}-", MENU_ANTIALIASING, HUD_COLOR_VALUE),
            ],
            [  # Line Break
            ],
            [ # Current round number
                self.text_medium.render("Round ", MENU_ANTIALIASING, HUD_COLOR_LABEL), 
                self.text_medium.render(str(round_num), MENU_ANTIALIASING, HUD_COLOR_VALUE)
            ],
            [ # Current time elapsed
                self.text_medium.render(f"{time_elapsed:.1f}s", MENU_ANTIALIASING, HUD_COLOR_VALUE)
            ],
            [ # Line Break
            ],
            [ # Min round duration
                self.text_small.render("Min: ", MENU_ANTIALIASING, HUD_COLOR_LABEL), 
                self.text_small.render(f"{time_min:.2f}s", MENU_ANTIALIASING, HUD_COLOR_VALUE)
            ],
            [ # Max round duration
                self.text_small.render("Max: ", MENU_ANTIALIASING, HUD_COLOR_LABEL), 
                self.text_small.render(f"{time_max:.2f}s", MENU_ANTIALIASING, HUD_COLOR_VALUE)
            ],
            [ # Avg round duration
                self.text_small.render("Avg: ", MENU_ANTIALIASING, HUD_COLOR_LABEL), 
                self.text_small.render(f"{time_avg:.2f}s", MENU_ANTIALIASING, HUD_COLOR_VALUE)
            ],
        ]

        x, y = HUD_SPACING, line_start

        surface_width = surface.get_width()

        for row in rows:
            # Empty lists are for blank spaces
            if not row:
                y += HUD_SPACING
                continue

            # Calculate total row width for alignment
            row_width = sum(segment.get_width() for segment in row if segment is not None) + HUD_SPACING * (len(row) - 1)
            max_height = max((segment.get_height() for segment in row if segment is not None), default=0)

            if text_align == "right":
                x_cursor = surface_width - HUD_SPACING - row_width
            else:
                x_cursor = x

            for segment in row:
                if segment is not None:
                    surface.blit(segment, (x_cursor, y))
                    x_cursor += segment.get_width() + HUD_SPACING
            y += max_height if max_height > 0 else HUD_SPACING




        # # Round
        # if round_num is not None:
        #     label = self.text_medium.render("Round ", MENU_ANTIALIASING, HUD_COLOR_LABEL)
        #     value = self.text_medium.render(str(round_num), MENU_ANTIALIASING, HUD_COLOR_VALUE)
        #     surface.blit(label, (x, y))
        #     surface.blit(value, (x + label.get_width(), y))
        #     y += label.get_height()

        # # Elapsed
        # if elapsed is not None:
        #     value = self.text_medium.render(f"{elapsed:.1f}s", MENU_ANTIALIASING, HUD_COLOR_VALUE)
        #     surface.blit(value, (x, y))
        #     y += value.get_height() + HUD_SPACING
        # # Min/Max/Avg

        # for label_text, stat_val in [("Min: ", time_min), ("Max: ", time_max), ("Avg: ", time_avg)]:
        #     if stat_val is not None:
        #         label = self.text_small.render(label_text, MENU_ANTIALIASING, HUD_COLOR_LABEL)
        #         value = self.text_small.render(f"{stat_val:.2f}s", MENU_ANTIALIASING, HUD_COLOR_VALUE)
        #         surface.blit(label, (x, y))
        #         surface.blit(value, (x + label.get_width(), y))
        #         y += max(label.get_height(), value.get_height())


    def _render_human_stats(self, surface):
        """
        Render human stats using _render_stats utility.
        """
        game_count = len(globals.player_round_times) + 1
        elapsed = time.time() - getattr(globals, 'run_start', 0)
        run_times = globals.player_round_times or []
        min_time = min(run_times) if run_times else 0.0
        max_time = max(run_times) if run_times else 0.0
        avg_time = (sum(run_times) / len(run_times)) if run_times else 0.0
        self._render_stats(
            surface,
            line_start=(HUD_SPACING, HUD_SPACING),
            round_num=game_count,
            elapsed=elapsed,
            min_time=min_time,
            max_time=max_time,
            avg_time=avg_time
        )

    def _render_model_stats(self, surface):
        """
        
        """
        pass


class Pillar:
    """
    
    """
    pillar_image = None
    total_grid_size_x = None
    total_grid_size_y = None

    _initialized = False

    @classmethod
    def _setup(cls):
        cls.total_grid_size_x = PILLAR_NUM_COLUMN * PILLAR_RECT_BODY.width + (PILLAR_NUM_COLUMN - 1) * (PILLAR_SPACING - 16)
        cls.total_grid_size_y = (PILLAR_NUM_COLUMN - 1) * (PILLAR_RECT_BOTTOM.height + PILLAR_SPACING) + PILLAR_RECT_BODY.height

        # Lazy-load pillar image once after pygame.init()
        surface = pygame.Surface(PILLAR_RECT_SURFACE.size, pygame.SRCALPHA)
        try:
            image = pygame.image.load("assets/pillar.png").convert_alpha()
            image = pygame.transform.scale(image, PILLAR_RECT_IMAGE.size)
        except:
            image = pygame.Surface(PILLAR_RECT_IMAGE.size)
            image.fill("#FF00FF")
        surface.blit(image, PILLAR_RECT_IMAGE.topleft)
        cls.pillar_image = surface

    @staticmethod
    def map_relative_position(col: int, row: int):
        """
        Return the top-left pixel coordinates (x, y) for a grid cell (col,row).
        """
        start_x = (globals.screen_rect.width - Pillar.total_grid_size_x) // 2
        start_y = (globals.screen_rect.height - Pillar.total_grid_size_y) // 2

        x = start_x + col * (PILLAR_RECT_BOTTOM.width + PILLAR_SPACING) - row * 16
        y = start_y + row * (PILLAR_RECT_BOTTOM.height + PILLAR_SPACING)
        
        return x, y

    def __init__(self, col, row):
        """
        
        """
        if not Pillar._initialized:
            Pillar._setup()
            Pillar._initialized = True
        
        self.col = col
        self.row = row

        self.image = Pillar.pillar_image
        self.position = pygame.Vector2(*Pillar.map_relative_position(self.col, self.row))
        self.rect = self.image.get_rect(topleft=self.position)

    def update(self, events):
        """
        
        """
        self.position.xy = Pillar.map_relative_position(self.col, self.row)
        self.rect.topleft = self.position

    def render(self, surface):
        """
        
        """
        surface.blit(self.image, self.position)


class Screen:
    """

    """
    pillar_image = None

    def __init__(self):
        """
        
        """
        # Must be loaded first
        self.surface = pygame.display.set_mode(SCREEN_INIT_RECT[2:], pygame.RESIZABLE, pygame.SRCALPHA)

        # Lazy-load pillar image once after pygame.init()
        if Screen.pillar_image is None:
            image = pygame.Surface(SCREEN_PILLAR_INIT_RECT[2:], pygame.SRCALPHA)
            try:
                asset = pygame.image.load("assets/pillar.png").convert_alpha()
                image.blit(asset, (0,0))
            except Exception as e:
                image.fill("#00FF00")
            Screen.pillar_image = image

        pygame.display.set_caption("To Dodge?")

        self.elements = []

        for row in range(PILLAR_NUM_ROW):
            for col in range(PILLAR_NUM_COLUMN):
                self.elements.append(Pillar(col, row))

        self.elements.append(HUD())


    def update(self, events):
        """
        
        """
        globals.screen_rect.width = self.surface.get_width()
        globals.screen_rect.height = self.surface.get_height()

        for element in self.elements:
            element.update(events)

    def render(self, all_sprites):
        """
        
        """
        self.surface.fill("#f8f9fa")

        for element in self.elements:
            element.render(self.surface)

        if all_sprites:
            all_sprites.draw(self.surface)

    def render_start(self):
        self.surface.fill("#FFFFFF")

        pillars = []
        for element in self.elements:
            if isinstance(element, Pillar):
                pillars.append(element)
                element.render(self.surface)
                pygame.display.flip()
                pygame.time.wait(40)

    def _draw_grid(self):
        """
        
        """

