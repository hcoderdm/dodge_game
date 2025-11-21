# main.py

import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, GAME_FPS, MENU_FPS, GAME_STATE_START, GAME_STATE_RUNNING, GAME_STATE_PAUSED, GAME_STATE_OVER
from screen import Screen
from player import Player
from projectile import Projectile
from menu import StartMenu, PauseMenu, GameOverMenu


def main():
    """
    Main entry point for the game.
    Initializes pygame, sets up display and clock,
    creates the player, and runs the main loop.
    """
    # Initialize pygame
    pygame.init()

    # Set up screen
    screen = Screen(SCREEN_WIDTH, SCREEN_HEIGHT)
    clock = pygame.time.Clock()

    # Game state variable
    game_state = GAME_STATE_START

    all_sprites = pygame.sprite.Group()

    # Create player
    player = Player(0, 0)  # Start at top-left grid cell (0,0)
    all_sprites.add(player)

    # Create projectiles
    for _ in range(4):
        all_sprites.add(Projectile())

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
            for _ in range(4):
                all_sprites.add(Projectile())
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

        # Check for collision between player and any projectile
        for sprite in all_sprites:
            if isinstance(sprite, Projectile):
                if player.rect.colliderect(sprite.rect):
                    game_state = GAME_STATE_OVER
                    break

        # Render all entities
        screen.render(all_sprites)
        clock.tick(GAME_FPS)


if __name__ == "__main__":
    main()
