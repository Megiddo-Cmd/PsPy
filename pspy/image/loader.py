from pathlib import Path

from ..graphics import Image

SUPPORTED_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".bmp", ".webp"})


def load(path: str | Path) -> Image:
    """Load an image reference and read dimensions when Pillow is installed."""
    image_path = Path(path)
    if image_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"unsupported image format: {image_path.suffix or '<none>'}")
    width = height = None
    try:
        from PIL import Image as PillowImage
    except ImportError:
        pass
    else:
        with PillowImage.open(image_path) as decoded:
            width, height = decoded.size
    return Image(image_path, width, height)
