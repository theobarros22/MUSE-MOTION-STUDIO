"""Filtro de desenho animado antigo V2 (otimizado ~5x com Pillow C GaussianBlur)."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter


def _mapa_manchas(h: int, w: int, seed: int = 777) -> np.ndarray:
    """Gera textura suave e estática de manchas sutis de papel/tinta."""
    rng = np.random.default_rng(seed)
    base = rng.uniform(0.0, 255.0, (h // 16 + 2, w // 16 + 2)).astype(np.uint8)
    img = Image.fromarray(base, mode="L").filter(ImageFilter.GaussianBlur(radius=2.2))
    img = img.resize((w, h), Image.Resampling.BILINEAR)
    arr = np.asarray(img, dtype=np.float32)
    arr = (arr - arr.mean()) / (arr.std() + 1e-5)
    return np.clip(arr * 0.45, -1.0, 1.0)


def _mapa_vinheta(h: int, w: int) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / max(1, w - 1) - 0.5) * 2.0
    ny = (yy / max(1, h - 1) - 0.5) * 2.0
    dist2 = nx * nx * 0.85 + ny * ny * 1.05
    v = 1.0 - np.clip((dist2 - 0.45) * 0.22, 0.0, 0.24)
    return v[:, :, None]


_CACHE_ESTATICO: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]] = {}


def aplicar_acabamento_retro(img_rgb: Image.Image, frame_idx: int = 0) -> Image.Image:
    """
    Acabamento retrô V2 (~5x mais rápido via Pillow C):
    1. Suaviza tinta ~1 px + unsharp mask (raio 5, 60%) -> leve borda pálida nos traços.
    2. Manchas suaves sobre preenchimentos planos.
    3. Desfoca canais de cor (Cb/Cr) em meia resolução + desloca 2 px fora de registro.
    4. Tom quente, pretos elevados a marrom profundo (#170b08), vinheta leve e grão fino só na luminância.
    """
    rgb = img_rgb.convert("RGB")
    w, h = rgb.size
    if (h, w) not in _CACHE_ESTATICO:
        _CACHE_ESTATICO[(h, w)] = (_mapa_manchas(h, w), _mapa_vinheta(h, w))
    manchas, vinheta = _CACHE_ESTATICO[(h, w)]

    # 1. Suavizar ~1 px + Unsharp mask (raio 5, 60%) em C puro (Pillow)
    suave1 = rgb.filter(ImageFilter.GaussianBlur(radius=0.95))
    nitida = suave1.filter(ImageFilter.UnsharpMask(radius=4.5, percent=60, threshold=2))

    # 2. YCbCr nativo no Pillow para separar luminância (Y) e cor (Cb/Cr)
    y_im, cb_im, cr_im = nitida.convert("YCbCr").split()
    # Desfoque apenas nos canais de cor (muito mais rápido em meia resolução)
    cb_blur = cb_im.resize((w // 2, h // 2), Image.Resampling.BILINEAR).filter(
        ImageFilter.GaussianBlur(radius=1.0)
    ).resize((w, h), Image.Resampling.BILINEAR)
    cr_blur = cr_im.resize((w // 2, h // 2), Image.Resampling.BILINEAR).filter(
        ImageFilter.GaussianBlur(radius=1.0)
    ).resize((w, h), Image.Resampling.BILINEAR)

    y_arr = np.asarray(y_im, dtype=np.float32)
    cb_arr = np.roll(np.asarray(cb_blur, dtype=np.float32) - 128.0, shift=(1, -2), axis=(0, 1))
    cr_arr = np.roll(np.asarray(cr_blur, dtype=np.float32) - 128.0, shift=(-1, 2), axis=(0, 1))

    # 3. Manchas suaves + granulação fina APENAS na luminância
    rng = np.random.default_rng(10000 + frame_idx * 37)
    grao = rng.normal(0.0, 3.4, size=(h, w)).astype(np.float32)
    y_final = np.clip(y_arr + manchas * 6.0 + grao, 0.0, 255.0)

    # 4. Volta para RGB
    r = y_final + 1.402 * cr_arr
    g = y_final - 0.344136 * cb_arr - 0.714136 * cr_arr
    b = y_final + 1.772 * cb_arr
    out = np.stack([r, g, b], axis=-1)

    # 5. Tom quente + pretos elevados a marrom profundo (#170b08 = 23, 11, 8) + vinheta leve
    out[:, :, 0] = out[:, :, 0] * 1.03 + 2.5
    out[:, :, 1] = out[:, :, 1] * 0.995 + 1.0
    out[:, :, 2] = out[:, :, 2] * 0.94

    piso = np.array([23.0, 11.0, 8.0], dtype=np.float32)
    out = piso + (255.0 - piso) * (np.clip(out, 0.0, 255.0) / 255.0)
    out = np.clip(out * vinheta, 0.0, 255.0).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")
