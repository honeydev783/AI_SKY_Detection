from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from io import BytesIO
from PIL import Image, ImageEnhance
import torch
import numpy as np
import cv2
import tempfile
# from model import get_model  # from your existing model.py
from process import main_process

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Loading sky segmentation model weights...")
WEIGHT_PATH = "weights_cpu/sky_u2netp_best.pth"
print("Weights ready at:", WEIGHT_PATH)

@app.post("/process")
async def process_image(image: UploadFile = File(...), sky: UploadFile = File(...)):
    import tempfile, os

    # Read uploaded image into memory
    image_bytes = await image.read()
    np_img = np.frombuffer(image_bytes, np.uint8)
    cv_img = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

    if cv_img is None:
        raise ValueError("❌ Failed to decode uploaded image")

    # Save temporarily because `main_process` expects a file path
    tmp_file = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
    cv2.imwrite(tmp_file.name, cv_img)
    tmp_file_path = tmp_file.name
    tmp_file.close()  # 👈 ensure it's flushed and closed

    if not os.path.exists(tmp_file_path):
        raise FileNotFoundError(f"❌ Temp file not found: {tmp_file_path}")

    # Call your new masking pipeline
    print(f"Running new mask pipeline on: {tmp_file_path}")
    result = main_process(tmp_file_path, WEIGHT_PATH)

    # Ensure result is 3-channel before saving
    if result is None:
        raise ValueError("❌ main_process returned None (check inside process.py)")
    if result.ndim == 2:
        result = cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)

    # Convert to JPEG stream
    _, buffer = cv2.imencode(".jpg", result)
    buf = BytesIO(buffer.tobytes())
    buf.seek(0)

    # Clean up temp file
    try:
        os.remove(tmp_file_path)
    except Exception:
        pass

    return StreamingResponse(buf, media_type="image/jpeg")
