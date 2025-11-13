import cv2
import numpy as np
import torch
from scipy.ndimage import binary_fill_holes
from infer import predict_full
from model_mask import get_model
# import matplotlib.pyplot as plt
import os

def close_image(img, kernel):
    # Check if image exists
    return cv2.morphologyEx(img, cv2.MORPH_CLOSE, kernel)

def remove_holes(img):
    """
    Fill black holes in white regions using scipy.
    Then invert and fill white holes in black regions.
    """
    cv2.imwrite('temp.png', img)
    _, binary = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
    # Ensure binary: 0 and 1
    bin_norm = (binary == 255).astype(bool)

    # Step 1: Fill black holes (inside white regions)
    filled_black = binary_fill_holes(bin_norm)

    # Step 2: Fill white holes (inside black regions) → work on inverted
    filled_both = binary_fill_holes(~filled_black)

    # Convert back to 0/255
    result = (~filled_both).astype(np.uint8) * 255
    return result



