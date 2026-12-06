"""Rasterização de SVG em 2x com transparência usando resvg_py (cache controlado para baixa RAM)."""
from __future__ import annotations

import io
from functools import lru_cache
from PIL import Image
import resvg_py


@lru_cache(maxsize=64)
def _svg_para_pil_cached(svg_str: str, zoom: float) -> Image.Image:
    png_bytes = resvg_py.svg_to_bytes(svg_string=svg_str, zoom=zoom)
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")


def svg_para_pil(svg_str: str, zoom: float = 2.0, usar_cache: bool = True) -> Image.Image:
    """Converte string SVG em imagem Pillow RGBA. Use usar_cache=False para camadas animadas por quadro."""
    if usar_cache:
        return _svg_para_pil_cached(svg_str, zoom)
    png_bytes = resvg_py.svg_to_bytes(svg_string=svg_str, zoom=zoom)
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")
