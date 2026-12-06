"""Legendas nítidas em amarelo (#ffe21a), arredondadas, contorno escuro, fade-in de 3 quadros."""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

try:
    import vollare.fontes as vfontes
except Exception:
    vfontes = None

COR_LEGENDA = (255, 226, 26)  # #ffe21a
COR_CONTORNO = (23, 11, 8)    # #170b08


def _carregar_fonte(tamanho: int) -> ImageFont.FreeTypeFont:
    if vfontes is not None:
        for fam in ("Rubik", "Nunito", "Kanit"):
            for peso in ("ExtraBold", "Bold", "Black", 800, 700):
                try:
                    return vfontes.carregar(fam, tamanho, peso=peso)
                except Exception:
                    continue
    for cand in (
        Path(r"C:\vollare_fontes\google-fonts\rubik\Rubik-ExtraBold.ttf"),
        Path(r"C:\vollare_fontes\google-fonts\rubik\Rubik-Bold.ttf"),
        Path(r"C:\vollare_fontes\google-fonts\nunito\Nunito-ExtraBold.ttf"),
        Path(r"C:\Windows\Fonts\ARLRDBD.TTF"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
    ):
        if cand.exists():
            return ImageFont.truetype(str(cand), tamanho)
    return ImageFont.load_default(size=tamanho)


def desenhar_legenda(
    img_rgb: Image.Image,
    texto: str,
    quadros_desde_inicio: int,
    y_ratio: float = 0.84,
) -> Image.Image:
    """Desenha bloco de 1–3 palavras centralizado na parte inferior, com fade-in de 3 quadros."""
    if not texto or not texto.strip():
        return img_rgb

    w, h = img_rgb.size
    tamanho = int(min(w, h) * 0.082)
    fonte = _carregar_fonte(tamanho)
    contorno = max(7, int(tamanho * 0.13))

    # Fade-in nos 3 primeiros quadros (0 -> 0.35, 1 -> 0.65, 2 -> 0.88, >=3 -> 1.0)
    alphas = (0.38, 0.68, 0.90)
    fator_alpha = alphas[quadros_desde_inicio] if quadros_desde_inicio < 3 else 1.0

    camada = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(camada)
    txt = texto.strip().upper()
    bbox = draw.textbbox((0, 0), txt, font=fonte, stroke_width=contorno)
    tw = bbox[2] - bbox[0]
    # Auto-ajuste para nunca encostar nas bordas em frases de 3 palavras longas
    max_tw = int(w * 0.86)
    if tw > max_tw and tamanho > 32:
        tamanho = max(32, int(tamanho * (max_tw / tw)))
        fonte = _carregar_fonte(tamanho)
        contorno = max(5, int(tamanho * 0.13))
        bbox = draw.textbbox((0, 0), txt, font=fonte, stroke_width=contorno)
        tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (w - tw) // 2 - bbox[0]
    y = int(h * y_ratio) - th // 2 - bbox[1]

    alpha_byte = int(255 * fator_alpha)
    # Sombra projetada curta sépia
    draw.text(
        (x + 4, y + 6),
        txt,
        font=fonte,
        fill=(23, 11, 8, int(alpha_byte * 0.75)),
        stroke_width=contorno,
        stroke_fill=(23, 11, 8, int(alpha_byte * 0.75)),
    )
    draw.text(
        (x, y),
        txt,
        font=fonte,
        fill=(*COR_LEGENDA, alpha_byte),
        stroke_width=contorno,
        stroke_fill=(*COR_CONTORNO, alpha_byte),
    )

    base = img_rgb.convert("RGBA")
    return Image.alpha_composite(base, camada).convert("RGB")
