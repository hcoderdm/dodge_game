# helpers.py

import random
import pygame
import numpy as np

def bound_biased_random(low, high, strength=0.5):
	"""
	Returns a random float in [low, high] biased towards the bounds (U-shaped PDF).
	The 'strength' parameter controls the bias (0 < strength < 1).
	"""
	if not (0 < strength < 1):
		raise ValueError("strength must be between 0 and 1 (exclusive)")
	u = np.random.beta(strength, strength)
	return low + (high - low) * u

# def round_vector(vector):
#     """
# 	Private method to round a pygame.Vector2 to 4 decimals."""
#     return pygame.Vector2(round(vec.x, 4), round(vec.y, 4))