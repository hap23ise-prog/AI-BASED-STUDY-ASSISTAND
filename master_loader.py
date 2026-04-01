import os
from pathlib import Path
from ingestion.pdf_loader import load_pdf
from ingestion.image_loader import load_image, load_handwritten
from ingestion.text_loader import load_text, load_docx

LOADERS = {
    ".pdf":  load_pdf,
    ".txt":  load_text,
    ".md":   load_text,
    ".docx": load_docx,
    ".doc":  load_docx,
    ".png":  load_image,
    ".jpg":  load_image,
    ".jpeg": load_image,
    ".bmp":  load_image,
    ".tiff": load_image,
    ".tif":  load_image,
}

HANDWRITING_KEYWORDS = ["_hw", "_handwritten", "_written", "_hand"]

def load_any_file(file_path: str) -> str:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = path.suffix.lower()
    stem = path.stem.lower()

    is_handwritten = (
        any(kw in stem for kw in HANDWRITING_KEYWORDS)
        and ext in {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"}
    )

    if is_handwritten:
        loader = load_handwritten
    elif ext in LOADERS:
        loader = LOADERS[ext]
    else:
        raise ValueError(f"Unsupported file type: {ext}. Supported: {', '.join(LOADERS)}")

    text = loader(str(path))

    if not text or not text.strip():
        raise RuntimeError(
            f"No text extracted from '{path.name}'. "
            "For handwritten notes, rename with '_hw' suffix (e.g. notes_hw.jpg)"
        )
    return text

def get_supported_formats():
    return sorted(LOADERS.keys())