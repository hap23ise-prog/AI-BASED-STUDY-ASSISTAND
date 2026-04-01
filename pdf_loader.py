import fitz  # PyMuPDF
from pathlib import Path
import os


def load_pdf(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        return "File not found."

    doc = fitz.open(str(path))
    full_text = []
    scanned_pages = []

    for i in range(len(doc)):
        page = doc[i]
        text = page.get_text("text")

        if text.strip():
            full_text.append(f"\n--- Page {i+1} ---\n{text.strip()}")
        else:
            scanned_pages.append(i)
            full_text.append(f"\n--- Page {i+1} [Scanned] ---\n")

    # OCR for scanned pages
    if scanned_pages:
        ocr_texts = _ocr_pages(str(path), scanned_pages)

        for idx, page_num in enumerate(scanned_pages):
            marker = f"\n--- Page {page_num+1} [Scanned] ---\n"

            for j in range(len(full_text)):
                if full_text[j].startswith(marker):
                    full_text[j] = marker + ocr_texts[idx]

    doc.close()
    return "\n".join(full_text)


def _ocr_pages(file_path: str, page_numbers: list) -> list:
    try:
        import pytesseract
        from PIL import Image
        import io

        # ✅ Set Tesseract path (from your .env)
        pytesseract.pytesseract.tesseract_cmd = os.getenv(
            "TESSERACT_PATH",
            r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        )

    except ImportError:
        return ["[OCR dependencies not installed]"] * len(page_numbers)

    results = []

    try:
        doc = fitz.open(file_path)

        for page_num in page_numbers:
            page = doc[page_num]

            # High resolution for better OCR
            mat = fitz.Matrix(300 / 72, 300 / 72)
            pix = page.get_pixmap(matrix=mat)

            image = Image.open(io.BytesIO(pix.tobytes("png"))).convert("L")

            text = pytesseract.image_to_string(image, config="--psm 6")
            results.append(text.strip() if text else "[No text detected]")

        doc.close()

    except Exception as e:
        return [f"[OCR Error: {str(e)}]"] * len(page_numbers)

    return results