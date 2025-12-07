# _globals.py

import pygame
import time

from _config import (
    GAME_STATE_START,
    SCREEN_RECT
)


class GlobalState:
    def __init__(self):
        self.player_keys = ["human", "model"]
        self.debug_mode = False
        self.times = {key:[] for key in self.player_keys}
        self.state = GAME_STATE_START
        self.start_time = 0,
        self.screen_rect = SCREEN_RECT

    def get_max_time(self, player_key):
        """
        Docstring for get_max_time
        
        :param self: Description
        :param player_key: Description
        """
        if len(self.times[player_key]) > 1:
            return max(self.times[player_key])
        else:
            return 0

    def get_min_time(self, player_key):
        """
        Docstring for get_min_time
        
        :param self: Description
        :param player_key: Description
        """
        if len(self.times[player_key]) > 1:
            return min(self.times[player_key])
        else:
            return 0

    def get_avg_time(self, player_key):
        """
        Docstring for get_avg_time
        
        :param self: Description
        :param player_key: Description
        """
        if len(self.times[player_key]) > 1:
            return sum(self.times[player_key]) / len(self.times[player_key])
        else:
            return 0
        
    def get_attempt_number(self, player_key):
        """
        Docstring for get_round_number
        
        :param self: Description
        :param player_key: Description
        """
        return len(self.times[player_key]) + 1
    
    def get_attempt_start(self, player_key):
        """
        Docstring for get_attempt_start
        
        :param self: Description
        :param player_key: Description
        """
        return time.time() - (self.start_time + sum(self.times[player_key]))


# Shared instance
globals = GlobalState()
