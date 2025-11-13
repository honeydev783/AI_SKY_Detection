# infer.py
import torch
import cv2
import numpy as np
from model_mask import get_model
import argparse


# Gaussian weight
def gaussian_weight(size, sigma=None):
    if sigma is None:
        sigma = size // 4
    ax = np.arange(size)
    x, y = np.meshgrid(ax, ax)
    dist = (x - size//2)**2 + (y - size//2)**2
    return np.exp(-dist / (2 * sigma**2)).astype(np.float32)

weight_map = gaussian_weight(320)

def preprocess_tile(tile):
    tile = tile.astype(np.float32) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std  = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    tile = (tile - mean) / std
    tile = tile.transpose(2, 0, 1)[None]
    return torch.from_numpy(tile)

def predict_full(img_path, model, tile_size=320, stride=160):
    img = cv2.cvtColor(cv2.imread(img_path), cv2.COLOR_BGR2RGB)
    H, W = img.shape[:2]

    accum = np.zeros((H, W), dtype=np.float32)
    count = np.zeros((H, W), dtype=np.float32)

    model.eval()
    with torch.no_grad():
        # Compute tile start positions (include last border tiles)
        y_positions = list(range(0, max(H - tile_size, 0) + 1, stride))
        x_positions = list(range(0, max(W - tile_size, 0) + 1, stride))

        # Ensure last tiles reach the image edge
        if y_positions[-1] + tile_size < H:
            y_positions.append(H - tile_size)
        if x_positions[-1] + tile_size < W:
            x_positions.append(W - tile_size)

        # Slide over all positions
        for y in y_positions:
            for x in x_positions:
                tile = img[y:y+tile_size, x:x+tile_size]
                tile_tensor = preprocess_tile(tile)
                out = model(tile_tensor)[-1]
                prob = torch.sigmoid(out).numpy()[0, 0]

                accum[y:y+tile_size, x:x+tile_size] += prob * weight_map
                count[y:y+tile_size, x:x+tile_size] += weight_map

    mask = accum / (count + 1e-6)
    mask = (mask > 0.5).astype(np.uint8) * 255
    return mask


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--img', type=str, required=True)
    parser.add_argument('--weight', type=str, default="weights_cpu/sky_u2netp_best.pth")
    parser.add_argument('--out', type=str, default="sky_mask_2.png")
    args = parser.parse_args()

    model = get_model()
    model.load_state_dict(torch.load(args.weight, map_location='cpu'))
    print(f"Loaded {args.weight} on CPU")

    mask = predict_full(args.img, model)
    cv2.imwrite(args.out, mask)
    print(f"Saved: {args.out}")
