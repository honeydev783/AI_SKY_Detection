# --------------------------------------------------------------
# extract_human.py
# --------------------------------------------------------------
import os
import argparse
import cv2
import numpy as np
import torch
from PIL import Image
from model import U2NET          # <-- your U²-Net definition

# ------------------------------------------------------------------
# 1. U²-Net inference (same as previous answer, but returned as mask)
# ------------------------------------------------------------------
def u2net_mask(img_path: str, model_path: str, device: str = None) -> np.ndarray:
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"

    # Load model
    net = U2NET(3, 1)
    net.load_state_dict(torch.load(model_path, map_location=device))
    net.to(device)
    net.eval()

    # Read with OpenCV
    bgr = cv2.imread(img_path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(img_path)
    orig_h, orig_w = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

    # Resize to network input (320 px short side)
    h, w = rgb.shape[:2]
    scale = 320 / min(h, w)
    new_h, new_w = int(round(h * scale)), int(round(w * scale))
    resized = cv2.resize(rgb, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    # To tensor
    tensor = torch.from_numpy(resized.transpose(2, 0, 1)).float() / 255.0
    tensor = tensor.unsqueeze(0).to(device)

    # Forward
    with torch.no_grad():
        d1, *_ = net(tensor)
        pred = (d1[:, 0] - d1[:, 0].min()) / (d1[:, 0].max() - d1[:, 0].min() + 1e-8)

    mask = (pred.squeeze(0).cpu().numpy() * 255).astype(np.uint8)
    mask = cv2.resize(mask, (orig_w, orig_h), interpolation=cv2.INTER_LINEAR)
    bgra = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA)
    return mask, bgr, bgra  # mask + original BGR image


# ------------------------------------------------------------------
# 2. Extraction helpers
# ------------------------------------------------------------------
def extract_rgba(mask: np.ndarray, bgr: np.ndarray, blur_kernel: int = 11) -> np.ndarray:
    """
    Returns RGBA image (uint8) with transparent background.
    Optional Gaussian blur on mask for smoother edges.
    """
    if blur_kernel > 1:
        mask = cv2.GaussianBlur(mask, (blur_kernel, blur_kernel), 0)
    mask_3d = mask[..., np.newaxis]
    rgba = np.concatenate([bgr, mask_3d], axis=2)   # BGR + Alpha
    return rgba


def extract_opaque(mask: np.ndarray, bgr: np.ndarray, bg_color=(0,0,0)) -> np.ndarray:
    """
    Returns BGR image with human on solid background.
    """
    bg = np.full_like(bgr, bg_color, dtype=np.uint8)
    fg_mask = mask[..., np.newaxis] / 255.0
    result = (bgr * fg_mask + bg * (1 - fg_mask)).astype(np.uint8)
    return result


def paste_on_background(
    mask: np.ndarray,
    bgr: np.ndarray,
    bg_image_path: str | np.ndarray,
) -> np.ndarray:
    """
    Paste extracted human onto another background (image file or np array).
    """
    if isinstance(bg_image_path, str):
        bg = cv2.imread(bg_image_path, cv2.IMREAD_COLOR)
    else:
        bg = bg_image_path

    # Resize background to match foreground
    bg = cv2.resize(bg, (bgr.shape[1], bgr.shape[0]), interpolation=cv2.INTER_LINEAR)

    fg_mask = mask[..., np.newaxis] / 255.0
    result = (bgr * fg_mask + bg * (1 - fg_mask)).astype(np.uint8)
    return result


# ------------------------------------------------------------------
# 3. CLI
# ------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract human from a single photo using U²-Net + OpenCV"
    )
    parser.add_argument("image", type=str, help="Input photo (with person)")
    parser.add_argument("model", type=str, help="Path to u2net.pth")
    parser.add_argument(
        "-o", "--output", type=str, default="output",
        help="Folder to save results (default: ./output/)"
    )
    parser.add_argument(
        "--bg", type=str, default=None,
        help="Optional background image to paste onto"
    )
    parser.add_argument(
        "--blur", type=int, default=11,
        help="Gaussian blur kernel for smoother alpha edges (odd number)"
    )
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)

    # --------------------------------------------------------------
    # Run inference
    # --------------------------------------------------------------
    print("Running U²-Net...")
    mask, original_bgr = u2net_mask(args.image, args.model)

    # --------------------------------------------------------------
    # 1. Save raw mask
    # --------------------------------------------------------------
    mask_path = os.path.join(args.output, "mask.png")
    cv2.imwrite(mask_path, mask)
    print(f"Mask saved -> {mask_path}")

    # --------------------------------------------------------------
    # 2. RGBA (transparent) PNG
    # --------------------------------------------------------------
    rgba = extract_rgba(mask, original_bgr, blur_kernel=args.blur)
    rgba_path = os.path.join(args.output, "human_rgba.png")
    cv2.imwrite(rgba_path, rgba)          # OpenCV writes BGRA, but PNG handles it
    # Use PIL to ensure correct alpha channel
    pil_rgba = Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA))
    pil_rgba.save(rgba_path)
    print(f"Transparent PNG -> {rgba_path}")

    # --------------------------------------------------------------
    # 3. Opaque on black background
    # --------------------------------------------------------------
    opaque = extract_opaque(mask, original_bgr, bg_color=(0, 0, 0))
    opaque_path = os.path.join(args.output, "human_black_bg.png")
    cv2.imwrite(opaque_path, opaque)
    print(f"Opaque (black bg) -> {opaque_path}")

    # --------------------------------------------------------------
    # 4. Optional: paste on custom background
    # --------------------------------------------------------------
    if args.bg:
        composite = paste_on_background(mask, original_bgr, args.bg)
        comp_path = os.path.join(args.output, "human_on_custom_bg.png")
        cv2.imwrite(comp_path, composite)
        print(f"Composite with custom bg -> {comp_path}")

    # --------------------------------------------------------------
    # Show results (optional)
    # --------------------------------------------------------------
    # cv2.imshow("Original", original_bgr)
    # cv2.imshow("Mask", mask)
    # cv2.imshow("Transparent (alpha)", rgba[..., :3])  # show BGR part
    # cv2.waitKey(0)
    # cv2.destroyAllWindows()