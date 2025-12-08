# _helpers.py

import os
import pygame


def create_mask(src_path: str, dst_path: str, outline_color: tuple = (255, 255, 255, 255)):
    """
    Create a mask for any image and draw an outline of the specified color around the non-transparent region.

    :param src_path: Path to the source image file.
    :type src_path: str
    :param dst_path: Path to save the outlined image.
    :type dst_path: str
    :param outline_color: RGBA color tuple for the outline (default: white).
    :type outline_color: tuple
    """
    # Initialize pygame and create a dummy display for image operations
    pygame.init()
    pygame.display.set_mode((1, 1))

    # Load source image with alpha channel
    src_img = pygame.image.load(src_path).convert_alpha()
    width, height = src_img.get_size()

    # Create a mask from the alpha channel of the image
    mask = pygame.mask.from_surface(src_img)

    # Copy the original image to draw the outline
    outline_img = src_img.copy()

    # Get the outline points from the mask
    outline_points = mask.outline()
    if len(outline_points) > 1:
        # Draw lines between consecutive outline points
        for i in range(len(outline_points)):
            pt1 = outline_points[i]
            pt2 = outline_points[(i+1) % len(outline_points)]
            pygame.draw.line(outline_img, outline_color, pt1, pt2, 1)

    # Save the outlined image to the destination path
    pygame.image.save(outline_img, dst_path)
    print(f"Saved outlined image to {dst_path}")


def scale_pixel_art(src_path, dst_path, factor=4):
    """
    Load an image, scale it by the given integer factor using nearest-neighbor (no blur), and save to dst_path.
    
    :param src_path: Path to the source image file.
    :param dst_path: Path to save the scaled image.
    :param factor: Integer scaling factor (default: 4).
    """
    if not os.path.isfile(src_path):
        raise FileNotFoundError(f"Input file not found: {src_path}")
    if not isinstance(factor, int) or factor < 1:
        raise ValueError("Scaling factor must be a positive integer.")
    img = pygame.image.load(src_path)
    w, h = img.get_size()
    img_scaled = pygame.transform.scale(img, (w*factor, h*factor))
    pygame.image.save(img_scaled, dst_path)
    print(f"Saved {factor}x scaled image to {dst_path}")
