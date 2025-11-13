import cv2
import numpy as np

def extract_alpha_mask(img):
    # Check if image has alpha channel
    if img.shape[2] == 4:
        # Split channels
        b, g, r, a = cv2.split(img)

        # Create mask: alpha=0 → white (255), alpha>0 → black (0)
        _, mask = cv2.threshold(a, 0, 255, cv2.THRESH_BINARY_INV)
    else:
        raise ValueError("Image has no alpha channel!")

    return mask
    
