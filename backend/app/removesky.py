import cv2
import numpy as np
from typing import List, Optional, Tuple

from color import COLOR_PALETTE

# Convert hex to BGR (OpenCV format)
def hex_to_bgr(hex_str: str) -> Tuple[int, int, int]:
    hex_str = hex_str.lstrip('#')
    return (int(hex_str[4:6], 16), int(hex_str[2:4], 16), int(hex_str[0:2], 16))

# Precompute BGR colors
PALETTE_BGR = [hex_to_bgr(h) for h in COLOR_PALETTE]
TOLERANCE = 15  # Color matching tolerance

def remove_matching_colors(origin_img, mask_img):

        img = origin_img.copy()
        h, w = img.shape[:2]

        # Create mask for matching palette colors
        palette_mask = np.zeros((h, w), dtype=np.uint8)
        for bgr in PALETTE_BGR:
            lower = np.array([max(0, c - TOLERANCE) for c in bgr], dtype=np.uint8)
            upper = np.array([min(255, c + TOLERANCE) for c in bgr], dtype=np.uint8)
            mask = cv2.inRange(img, lower, upper)
            palette_mask = cv2.bitwise_or(palette_mask, mask)

        # Final mask = in region AND in palette
        final_mask = cv2.bitwise_and(palette_mask, mask_img)

        # Optional: clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        final_mask = cv2.morphologyEx(final_mask, cv2.MORPH_CLOSE, kernel)

        # Apply transparency
        b, g, r = cv2.split(img)
        alpha = np.full_like(b, 255)
        alpha[final_mask == 255] = 0
        processed_bgra = cv2.merge([b, g, r, alpha])

        return processed_bgra