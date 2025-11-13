from infer import predict_full
from model_mask import get_model
from morph import close_image, remove_holes
from removesky import remove_matching_colors
from u2net_human_seg_test import paste_on_background, extract_rgba, u2net_mask
from mask import extract_alpha_mask
import cv2
import numpy as np
import torch
import argparse

def main_process(image_path, weight_path):
    # Create kernel (structuring element)
    original_img = cv2.imread(image_path)
    kernel = np.ones((50, 50), np.uint8)
    model = get_model()
    model.load_state_dict(torch.load(weight_path, map_location='cpu'))
    img = predict_full(image_path, model, tile_size=320, stride=160)

    # cv2.imwrite('predicted_mask.png', img)

    closed_img = close_image(img, kernel)
    devided_img = remove_holes(closed_img)
    # out_path = 'processed_image.png'
    # cv2.imwrite(out_path, devided_img)

    trans_img = remove_matching_colors(original_img, devided_img)
    # cv2.imwrite('final_transparent_image.png', trans_img)

    human_mask, bgr_image, bgra_image = u2net_mask(image_path, model_path='saved_models/u2net.pth')
    rgba_image = extract_rgba(human_mask, bgr_image, blur_kernel=11)
    # cv2.imwrite('human_rgba.png', rgba_image)
    pasted_img = paste_on_background(human_mask, bgra_image, trans_img)
    # cv2.imwrite('pasted_image.png', pasted_img)

    resimg = extract_alpha_mask(pasted_img)
    return resimg
