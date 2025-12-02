# helpers.py

import pygame
import os

def pot_mask():
    """
    
    """
    pygame.init()
    pygame.display.set_mode((1, 1))  # Dummy surface for convert_alpha

    SRC_PATH = os.path.join("assets", "rock.png")
    DST_PATH = os.path.join("assets", "rock2.png")

    # Load source image
    src_img = pygame.image.load(SRC_PATH).convert_alpha()
    width, height = src_img.get_size()

    # Create mask from alpha
    mask = pygame.mask.from_surface(src_img)

    # Create output surface (with alpha)
    outline_img = src_img.copy()

    # Draw 1-pixel white outline using lines
    outline_points = mask.outline()
    if len(outline_points) > 1:
        for i in range(len(outline_points)):
            pt1 = outline_points[i]
            pt2 = outline_points[(i+1) % len(outline_points)]
            pygame.draw.line(outline_img, (255,255,255,255), pt1, pt2, 1)

    # Save result as alpha PNG
    pygame.image.save(outline_img, DST_PATH)
    print(f"Saved outlined image to {DST_PATH}")
