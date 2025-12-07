# main.py

import argparse
import os
import pygame
import sys
import time

from game import HumanGameHandler, ModelGameHandler
from menu import GameOverMenu, LoadMenu, StartMenu
from screen import Screen

from _config import (
    GAME_DURATION,
    GAME_FPS,
    GAME_STATE_START,
    GAME_STATE_OVER,
    GAME_STATE_RUNNING,
    PROJECTILE_COUNT,
)
from _globals import globals


def main(model_path: str):
    """
    Main entry point for running the game loop. Initializes game state, menus, and handlers.
    
    :param model_path: Path to the trained model file (optional)
    :type model_path: str
    """
    def start():
        """
        Start a new game session, display the start menu, and reset game state.
        """
        globals.state = GAME_STATE_START

        StartMenu(screen.surface).run_until_key(pygame.K_RETURN)

        globals.start_time = time.time()

        human_game.reset()
        model_game.reset()

        globals.state = GAME_STATE_RUNNING

    def over():
        """
        Handle game over state, display the game over menu, and restart the game if needed.
        """
        globals.state = GAME_STATE_OVER
        GameOverMenu(screen.surface).run_until_key(pygame.K_r)
        start()

    # Initialise the pygame window
    pygame.init()

    screen = Screen()
    clock = pygame.time.Clock()
    human_game = HumanGameHandler()
    model_game = ModelGameHandler(model_path)

    # Display the start screen
    start()

    # game loop
    while True:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                return

        if time.time() - globals.start_time > GAME_DURATION:
            over()

        # Update all elements of the game
        screen.update(events)
        globals.screen_rect.size = screen.surface.size
        human_game.update(events)
        model_game.update(events)

        # Sequentially render all elements of the game
        screen.render()
        human_game.render(screen.surface)
        model_game.render(screen.surface)

        # Update the display
        pygame.display.flip()
        
        # Delay the loop to maintain a consistent FPS
        clock.tick(GAME_FPS)
    
    exit(0)


if __name__ == "__main__":
    """
    Parse command-line arguments and launch the main game function.

    **Usage:**

    .. code-block:: bash

        python main.py [--model [path/to/model.pt]] [--projectile-count N]

    **Options:**

    - ``--projectile-count N`` (optional):
        - If supplied, updates the value of ``projectile.count`` in ``_config.json`` and reloads ``_config.py`` so all globals reflect the new value.
        - This affects all code that imports ``PROJECTILE_COUNT`` from ``_config.py`` after the reload.

    - ``--model`` (optional):
        - If omitted, the model agent will act randomly.
        - If provided with a path, uses that model file.
        - If provided with no path (e.g. `--model`), then:
            - If PROJECTILE_COUNT == 1, uses models/dqn_20251207_110251-1000.pt
            - If PROJECTILE_COUNT == 2, uses models/dqn_20251207_111256-1000.pt
            - If PROJECTILE_COUNT == 3, uses models/dqn_20251207_111658-1000.pt
            - If PROJECTILE_COUNT == 4, uses models/dqn_20251207_111818-1000.pt
            - For any other PROJECTILE_COUNT, raises an error requiring a model path

    **Examples:**

    .. code-block:: bash

        python main.py
        python main.py --model
        python main.py --model models/dqn_20251205_161156-100.pt
        python main.py --projectile-count 3
    """
    parser = argparse.ArgumentParser(description="")
    parser.add_argument("--projectile-count", type=int, default=None, help="Override the projectile count (overrides PROJECTILE_COUNT from _config.py)")
    parser.add_argument("--model", nargs="?", const="", type=str, default=None, help="Path to the trained model")
    args = parser.parse_args()

    # If --projectile-count is supplied, update _config.json and reload _config.py
    if args.projectile_count is not None:
        import json
        import importlib
        config_path = os.path.join(os.path.dirname(__file__), "_config.json")
        with open(config_path, "r") as f:
            config_data = json.load(f)
        config_data["projectile"]["count"] = args.projectile_count
        with open(config_path, "w") as f:
            json.dump(config_data, f, indent=4)
        import _config
        importlib.reload(_config)
        PROJECTILE_COUNT = _config.PROJECTILE_COUNT

    # If --model is present but no path is provided, and PROJECTILE_COUNT in (1, 2, 3, 4), use a default model
    if args.model == "":
        if PROJECTILE_COUNT == 1:
            args.model = "models/dqn_20251207_110251-1000.pt"
        elif PROJECTILE_COUNT == 2:
            args.model = "models/dqn_20251207_111256-1000.pt"
        elif PROJECTILE_COUNT == 3:
            args.model = "models/dqn_20251207_111658-1000.pt"
        elif PROJECTILE_COUNT == 4:
            args.model = "models/dqn_20251207_111818-1000.pt"
        else:
            raise ValueError(
                f"--model flag requires a path when PROJECTILE_COUNT is not 1, 2, 3, or 4. "
                f"Received PROJECTILE_COUNT={PROJECTILE_COUNT} and no model path."
            )

    if args.model:
        if not (os.path.isfile(args.model) and args.model.endswith(".pt")):
            raise ValueError(f"--model must be a valid path to a .pt file, got: {args.model}")

    main(args.model)
    