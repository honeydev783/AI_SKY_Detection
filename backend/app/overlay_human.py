# overlay_transparent.py
from pathlib import Path
from PIL import Image, ImageOps

# ──────────────────────────────────────────────────────────────
# CHANGE THESE PATHS IF YOU MOVE THE FOLDERS
# ──────────────────────────────────────────────────────────────
SKY_FOLDER   = Path("output")   # <-- sky-removed PNGs
HUMAN_FOLDER = Path("human")    # <-- human mask PNGs
OUT_FOLDER   = Path("final")
OUT_FOLDER.mkdir(exist_ok=True)

# ──────────────────────────────────────────────────────────────
def overlay(sky_path: Path, human_path: Path, out_path: Path):
    sky   = Image.open(sky_path).convert("RGBA")
    mask  = Image.open(human_path).convert("RGBA")   # keep its own alpha!

    # Guarantee identical size
    if mask.size != sky.size:
        mask = mask.resize(sky.size, Image.LANCZOS)

    # 1. Start with the sky-removed image (already transparent)
    result = sky.copy()

    # 2. Wherever the human mask has opacity, paste the ORIGINAL sky pixels
    #    (this restores colour + sky details exactly under the person)
    if mask.getchannel("A").getextrema()[1] > 0:    # any opaque pixel?
        # Create a temporary layer that contains sky colours + human alpha
        human_layer = Image.new("RGBA", sky.size)
        human_layer.paste(sky, (0, 0))              # copy RGB from sky
        human_layer.putalpha(mask.getchannel("A")) # use human alpha

        # Composite: human on TOP of sky background
        result = Image.alpha_composite(result, human_layer)

    # 3. Save – PNG preserves every transparent pixel
    result.save(out_path, "PNG", compress_level=6)
    print(f"✓ {out_path.name}")

# ──────────────────────────────────────────────────────────────
def main():
    # Build a dict: base_name → sky_file
    sky_files = {
        f.stem.rsplit("_transparent", 1)[0]: f
        for f in SKY_FOLDER.glob("*.png")
        if f.is_file()
    }

    count = 0
    for human_file in HUMAN_FOLDER.glob("*_human.png"):
        name = human_file.stem.rsplit("_human", 1)[0]
        sky_file = sky_files.get(name)

        if not sky_file:
            print(f"⚠ No sky image for {human_file.name}")
            continue

        out_file = OUT_FOLDER / f"{name}_final.png"
        overlay(sky_file, human_file, out_file)
        count += 1

    print(f"\nDone! {count} transparent overlays → {OUT_FOLDER}")
