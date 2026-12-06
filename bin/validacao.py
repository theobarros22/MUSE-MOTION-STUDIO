"""Validadores puros da skill (sem ffmpeg, sem rede, sem Muse).

- Nome de referência 100% ASCII (regra 4 da SKILL.md).
- Prompt em 6 camadas (references/prompt_6_camadas_muse.md).
- STYLE LOCK verbatim em todos os segmentos.

Testados em tests/test_validacao.py.
"""
from __future__ import annotations

import re

_NOME_REF_RE = re.compile(r"^[A-Za-z0-9_-]+\.(jpg|jpeg|png|webp)$")
_CAMADAS = [
    (1, "FORMAT & DURATION"),
    (2, "STYLE LOCK & IDENTITY"),
    (3, "SETTING & LIGHTING"),
    (4, "TIMED ACTION BEATS"),
    (5, "CAMERA & MOTION LANGUAGE"),
    (6, "AMBIENT SOUND & STRICT CONSTRAINTS"),
]
_BATIDAS = ("0-3s", "3-7s", "7-10s")


def eh_nome_referencia_ascii(nome: str) -> bool:
    """True só para nomes como `ref_c01.jpg`: ASCII, sem espaços/acentos."""
    if not nome or not nome.isascii():
        return False
    return bool(_NOME_REF_RE.match(nome))


def validar_prompt_6_camadas(prompt: str) -> list[str]:
    """Devolve a lista de problemas do prompt (vazia = válido)."""
    erros: list[str] = []
    if not prompt or not prompt.strip():
        return ["prompt vazio"]
    for numero, titulo in _CAMADAS:
        if titulo not in prompt:
            erros.append(f"falta a camada [{numero}. {titulo}]")
    for batida in _BATIDAS:
        if batida not in prompt:
            erros.append(f"falta a batida {batida} na camada 4")
    if "bottom 25%" not in prompt.lower():
        erros.append("falta a reserva dos 25% inferiores para legendas")
    for proibido in ("NO text", "NO letters", "NO watermarks"):
        if proibido not in prompt:
            erros.append(f"falta a restrição '{proibido}'")
    return erros


def style_lock_presente(prompt: str, style_lock: str) -> bool:
    """True se o STYLE LOCK aparece palavra por palavra no prompt."""
    if not style_lock or not style_lock.strip():
        return False
    return style_lock.strip() in prompt
