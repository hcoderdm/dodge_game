# main.py

import pygame
import random

# === Game Configuration ===
WIDTH, HEIGHT = 800, 600
GAME_FPS = 60
MENU_FPS = 30

# === Player Configuration ===
PLAYER_SIZE = 40
PLAYER_SPEED = 5

# === Grid Configuration ===
GRID_SIZE = 5
SQUARE_SIZE = 40
GRID_SPACING = 10
GRID_COLOR = (128, 128, 128)

# === Ball Configuration ===
BALL_RADIUS = 20
BALL_SPEED = 8
BALL_COLOR = (255, 0, 0)

# === Game States ===
GAME_STATE_START = "start"
GAME_STATE_RUNNING = "running"
GAME_STATE_PAUSED = "paused"
GAME_STATE_OVER = "gameover"

class Screen:
    """
    Handles all rendering for the game: background, grid, sprites, etc.
    """
    def __init__(self, width, height):
        """
        Initializes the screen and sets up the display surface.

        ### Arguments ###

            width (int): Width of the screen.
            height (int): Height of the screen.

        """
        self.surface = pygame.display.set_mode((width, height))
        pygame.display.set_caption("To Dodge?")

    def update(self, events):
        """
        Handles screen-specific updates. (No logic for now)

        ### Arguments ###

            events (list): List of pygame events from the last tick.

        """
        pass

    def render(self, all_sprites):
        """
        Renders background, grid, and all sprites.

        ### Arguments ###

            all_sprites (pygame.sprite.Group): Group of all sprites to render.

        """
        self.surface.fill((0, 0, 0))
        self.draw_grid()
        all_sprites.draw(self.surface)
        pygame.display.flip()

    def draw_grid(self):
        """
        Draws a GRID_SIZE x GRID_SIZE grid of grey squares in the center of the screen with spacing.
        Uses global constants for grid configuration.
        """
        total_grid_size = GRID_SIZE * SQUARE_SIZE + (GRID_SIZE - 1) * GRID_SPACING
        start_x = (WIDTH - total_grid_size) // 2
        start_y = (HEIGHT - total_grid_size) // 2

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = start_x + col * (SQUARE_SIZE + GRID_SPACING)
                y = start_y + row * (SQUARE_SIZE + GRID_SPACING)
                pygame.draw.rect(self.surface, GRID_COLOR, (x, y, SQUARE_SIZE, SQUARE_SIZE))


class Player(pygame.sprite.Sprite):
    """
    Player sprite for the game.
    Handles player image, position, and movement logic.
    Movement methods allow the player to move in response to arrow key presses.
    Tracks its position relative to the grid using a pygame Vector2.
    """
    def __init__(self, grid_x, grid_y):
        """
        Initialize the player sprite.
        Sets up the image and rectangle for the player.
        Initializes grid position as a pygame Vector2.

        ### Arguments ###

            grid_x (int): Initial grid x position (column).
            grid_y (int): Initial grid y position (row).

        """
        super().__init__()
        self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE))
        self.image.fill((0, 255, 0))
        self.rect = self.image.get_rect()
        self.grid_pos = pygame.Vector2(grid_x, grid_y)
        self.update_pixel_position()

    def update(self, events):
        """
        Handles all per-frame updates for the player.
        Moves the player based on key events.

        ### Arguments ###

            events (list): List of pygame events from the last tick.

        """
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.move_left()
                elif event.key == pygame.K_RIGHT:
                    self.move_right()
                elif event.key == pygame.K_UP:
                    self.move_up()
                elif event.key == pygame.K_DOWN:
                    self.move_down()

    def move_left(self):
        """
        Move the player left by one grid cell.
        Updates the grid position and pixel position.
        """
        if self.grid_pos.x > 0:
            self.grid_pos.x -= 1
            self.update_pixel_position()

    def move_right(self):
        """
        Move the player right by one grid cell.
        Updates the grid position and pixel position.
        """
        if self.grid_pos.x < GRID_SIZE - 1:
            self.grid_pos.x += 1
            self.update_pixel_position()

    def move_up(self):
        """
        Move the player up by one grid cell.
        Updates the grid position and pixel position.
        """
        if self.grid_pos.y > 0:
            self.grid_pos.y -= 1
            self.update_pixel_position()

    def move_down(self):
        """
        Move the player down by one grid cell.
        Updates the grid position and pixel position.
        """
        if self.grid_pos.y < GRID_SIZE - 1:
            self.grid_pos.y += 1
            self.update_pixel_position()

    def update_pixel_position(self):
        """
        Updates the player's pixel position based on its grid position.
        """
        total_grid_size = GRID_SIZE * SQUARE_SIZE + (GRID_SIZE - 1) * GRID_SPACING
        start_x = (WIDTH - total_grid_size) // 2
        start_y = (HEIGHT - total_grid_size) // 2
        self.rect.x = start_x + int(self.grid_pos.x) * (SQUARE_SIZE + GRID_SPACING)
        self.rect.y = start_y + int(self.grid_pos.y) * (SQUARE_SIZE + GRID_SPACING)

    def render(self, surface):
        """
        Renders the player sprite onto the given surface.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the player on.

        """
        surface.blit(self.image, self.rect)

    # Render-related methods (none for now)


class Ball(pygame.sprite.Sprite):
    """
    Ball entity for the game.
    A circle that moves with a random velocity and bounces off screen edges.
    """
    def __init__(self):
        """
        Initializes the ball at a random position with a random velocity vector of fixed magnitude BALL_SPEED.

        ### Arguments ###

        (none)

        """
        super().__init__()
        
        self.image = pygame.Surface((BALL_RADIUS * 2, BALL_RADIUS * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, BALL_COLOR, (BALL_RADIUS, BALL_RADIUS), BALL_RADIUS)
        
        self.pos = pygame.Vector2(
            random.randint(BALL_RADIUS, WIDTH - BALL_RADIUS),
            random.randint(BALL_RADIUS, HEIGHT - BALL_RADIUS)
        )
        
        self.rect = self.image.get_rect()
        self.rect.center = self.pos
        
        angle = random.uniform(0, 2 * 3.141592653589793)
        self.velocity = pygame.Vector2(BALL_SPEED, 0).rotate_rad(angle)

    def update(self, events):
        """
        Updates the ball's position and handles bouncing off screen edges.

        ### Arguments ###

            events (list): List of pygame events from the last tick.

        """
        self.pos += self.velocity

        # Bounce off left/right
        if self.pos.x - BALL_RADIUS < 0:
            self.pos.x = BALL_RADIUS
            self.velocity.x *= -1
        elif self.pos.x + BALL_RADIUS > WIDTH:
            self.pos.x = WIDTH - BALL_RADIUS
            self.velocity.x *= -1

        # Bounce off top/bottom
        if self.pos.y - BALL_RADIUS < 0:
            self.pos.y = BALL_RADIUS
            self.velocity.y *= -1
        elif self.pos.y + BALL_RADIUS > HEIGHT:
            self.pos.y = HEIGHT - BALL_RADIUS
            self.velocity.y *= -1
        
        self.rect.center = self.pos

    def render(self, surface):
        """
        Renders the ball onto the given surface.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the ball on.

        """
        surface.blit(self.image, self.rect)


class Menu:
    """
    Base class for menus in the game.
    Handles common menu rendering and logic.
    """
    def __init__(self, surface):
        """
        Initializes the menu with a reference to the display surface and sets up fonts.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the menu on.

        """
        self.surface = surface
        self.font = pygame.font.SysFont(None, 72)
        self.small_font = pygame.font.SysFont(None, 36)

    def render(self):
        """
        Renders the menu. Should be overridden by subclasses.

        ### Arguments ###

        (none)

        """
        pass

    def wait_for_key(self):
        """
        Waits for the user to press any key to continue.

        ### Arguments ###

        (none)

        """
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                elif event.type == pygame.KEYDOWN:
                    waiting = False
            self.render()
            pygame.time.Clock().tick(MENU_FPS)


class StartMenu(Menu):
    """
    Handles the start menu display and logic.
    """
    def __init__(self, surface):
        """
        Initializes the start menu with a reference to the display surface.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the menu on.

        """
        super().__init__(surface)
        self.title_text = self.font.render("To Dodge?", True, (255, 255, 255))
        self.instruction_text = self.small_font.render("Press any key to start", True, (200, 200, 200))

    def render(self):
        """
        Renders the start menu.

        ### Arguments ###

        (none)

        """
        self.surface.fill((0, 0, 0))
        title_rect = self.title_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        instr_rect = self.instruction_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
        self.surface.blit(self.title_text, title_rect)
        self.surface.blit(self.instruction_text, instr_rect)
        pygame.display.flip()

    def wait_for_start(self):
        """
        Waits for the user to press any key to start the game.

        ### Arguments ###

        (none)

        """
        self.wait_for_key()


class PauseMenu(Menu):
    """
    Handles the pause menu display and logic.
    """
    def __init__(self, surface):
        """
        Initializes the pause menu with a reference to the display surface.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the menu on.

        """
        super().__init__(surface)
        self.title_text = self.font.render("Paused", True, (255, 255, 255))
        self.instruction_text = self.small_font.render("Press any key to resume", True, (200, 200, 200))

    def render(self):
        """
        Renders the pause menu.

        ### Arguments ###

        (none)

        """
        self.surface.fill((0, 0, 0))
        title_rect = self.title_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        instr_rect = self.instruction_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
        self.surface.blit(self.title_text, title_rect)
        self.surface.blit(self.instruction_text, instr_rect)
        pygame.display.flip()

    def wait_for_resume(self):
        """
        Waits for the user to press any key to resume the game.

        ### Arguments ###

        (none)

        """
        self.wait_for_key()


class GameOverMenu(Menu):
    """
    Handles the game over menu display and logic.
    """
    def __init__(self, surface):
        """
        Initializes the game over menu with a reference to the display surface.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the menu on.

        """
        super().__init__(surface)
        self.title_text = self.font.render("Game Over", True, (255, 0, 0))
        self.instruction_text = self.small_font.render("Press any key to restart", True, (200, 200, 200))

    def render(self):
        """
        Renders the game over menu.

        ### Arguments ###

        (none)

        """
        self.surface.fill((0, 0, 0))
        title_rect = self.title_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        instr_rect = self.instruction_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
        self.surface.blit(self.title_text, title_rect)
        self.surface.blit(self.instruction_text, instr_rect)
        pygame.display.flip()

    def wait_for_restart(self):
        """
        Waits for the user to press any key to restart the game.

        ### Arguments ###

        (none)

        """
        self.wait_for_key()


def main():
    """
    Main entry point for the game.
    Initializes pygame, sets up display and clock,
    creates the player, and runs the main loop.
    """
    # Initialize pygame
    pygame.init()

    # Set up screen
    screen = Screen(WIDTH, HEIGHT)
    clock = pygame.time.Clock()

    # Game state variable
    game_state = GAME_STATE_START

    all_sprites = pygame.sprite.Group()

    # Create player
    player = Player(0, 0)  # Start at top-left grid cell (0,0)
    all_sprites.add(player)

    # Create balls
    for _ in range(2):
        all_sprites.add(Ball())

    while True:
        if game_state == GAME_STATE_START:
            start_menu = StartMenu(screen.surface)
            start_menu.wait_for_start()
            game_state = GAME_STATE_RUNNING
            continue

        if game_state == GAME_STATE_PAUSED:
            pause_menu = PauseMenu(screen.surface)
            pause_menu.wait_for_resume()
            game_state = GAME_STATE_RUNNING
            continue

        if game_state == GAME_STATE_OVER:
            gameover_menu = GameOverMenu(screen.surface)
            gameover_menu.wait_for_restart()
            # Reset game entities
            all_sprites.empty()
            player = Player(0, 0)
            all_sprites.add(player)
            for _ in range(2):
                all_sprites.add(Ball())
            game_state = GAME_STATE_RUNNING
            continue

        # Game running
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    game_state = GAME_STATE_PAUSED
                elif event.key == pygame.K_e:
                    game_state = GAME_STATE_OVER

        # Update all entities
        screen.update(events)
        for sprite in all_sprites:
            sprite.update(events)

        # Render all entities
        screen.render(all_sprites)
        clock.tick(GAME_FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
