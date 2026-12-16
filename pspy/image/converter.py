"""Convert RGBA pixels to common PSP texture formats."""
from pathlib import Path
import struct
from typing import Iterable

FORMATS = frozenset({"RGBA8888", "RGB5650", "RGBA5551", "RGBA4444", "INDEXED8", "INDEXED4"})


def encode_pixels(pixels: Iterable[tuple[int, int, int, int]], format: str = "RGBA8888") -> bytes:
    format = format.upper()
    if format not in FORMATS:
        raise ValueError(f"unsupported PSP texture format: {format}")
    values = [tuple(max(0, min(255, int(channel))) for channel in pixel) for pixel in pixels]
    if format == "RGBA8888":
        return b"".join(bytes(pixel) for pixel in values)
    if format == "RGB5650":
        return b"".join(struct.pack("<H", ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)) for r, g, b, _ in values)
    if format == "RGBA5551":
        return b"".join(struct.pack("<H", ((r >> 3) << 11) | ((g >> 3) << 6) | ((b >> 3) << 1) | (a >> 7)) for r, g, b, a in values)
    if format == "RGBA4444":
        return b"".join(struct.pack("<H", ((r >> 4) << 12) | ((g >> 4) << 8) | ((b >> 4) << 4) | (a >> 4)) for r, g, b, a in values)
    if format == "INDEXED8":
        return _indexed(values, 256)
    return _indexed(values, 16, packed=True)


def convert_file(source: str | Path, output: str | Path, format: str = "RGBA8888") -> Path:
    try:
        from PIL import Image
    except ImportError as error:
        raise RuntimeError("convert_file() requires Pillow; install it with 'pip install Pillow'") from error
    with Image.open(source) as image:
        pixels = list(image.convert("RGBA").getdata())
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(encode_pixels(pixels, format))
    return target


def _indexed(values: list[tuple[int, int, int, int]], limit: int, packed: bool = False) -> bytes:
    palette: list[tuple[int, int, int, int]] = []
    indices: list[int] = []
    for pixel in values:
        if pixel not in palette:
            if len(palette) >= limit:
                raise ValueError(f"image contains more than {limit} colors")
            palette.append(pixel)
        indices.append(palette.index(pixel))
    if not packed:
        return bytes(indices)
    output = bytearray()
    for index in range(0, len(indices), 2):
        low = indices[index]
        high = indices[index + 1] if index + 1 < len(indices) else 0
        output.append(low | (high << 4))
    return bytes(output)
