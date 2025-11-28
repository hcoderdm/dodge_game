# helpers.py

import random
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

