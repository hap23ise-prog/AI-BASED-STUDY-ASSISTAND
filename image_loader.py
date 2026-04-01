import os
import pytesseract
from PIL import Image, ImageFilter, ImageEnhance
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

_path = os.getenv("TESSERACT_PATH")
if _path and os.path.exists(_path):
    pytesseract.pytesseract.tesseract_cmd = _path

def load_image(file_path: str) -> str:
    image = Image.open(str(Path(file_path)))
    processed = _preprocess_print(image)
    text = pytesseract.image_to_string(processed, lang="eng", config="--psm 3")
    if not text.strip():
        text = pytesseract.image_to_string(processed, lang="eng", config="--psm 6")
    return text

def load_handwritten(file_path: str) -> str:
    image = Image.open(str(Path(file_path)))
    try:
        processed = _preprocess_cv2(image)
    except ImportError:
        processed = _preprocess_pil(image)
    return pytesseract.image_to_string(processed, lang="eng", config="--psm 6 --oem 3")

def _preprocess_print(image):
    w, h = image.size
    if w < 1000:
        image = image.resize((int(w * 1000/w), int(h * 1000/w)), Image.LANCZOS)
    image = image.convert("L")
    image = ImageEnhance.Contrast(image).enhance(2.0)
    image = image.filter(ImageFilter.SHARPEN)
    return image.point(lambda x: 0 if x < 140 else 255, "1").convert("L")

def _preprocess_cv2(image):
    import cv2, numpy as np
    arr = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    if gray.shape[1] < 1200:
        scale = 1200 / gray.shape[1]
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    denoised = cv2.fastNlMeansDenoising(gray, h=10)
    thresh = cv2.adaptiveThreshold(denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                    cv2.THRESH_BINARY, 31, 10)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    return Image.fromarray(closed)

def _preprocess_pil(image):
    w, h = image.size
    if w < 1200:
        image = image.resize((1200, int(h * 1200/w)), Image.LANCZOS)
    image = image.convert("L")
    image = ImageEnhance.Contrast(image).enhance(3.0)
    image = ImageEnhance.Sharpness(image).enhance(2.0)
    return image.point(lambda x: 0 if x < 160 else 255, "1").convert("L")