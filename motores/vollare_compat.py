"""Compatibilidade local para o pacote `vollare` (externo, ausente neste repo).

Os motores Vox e Cinematico importavam `from vollare import entrega, qa`,
o que quebrava qualquer clone limpo com ImportError. Este módulo oferece
um fallback via ffmpeg (loudnorm -14 LUFS) com a mesma assinatura usada
pelos motores, e um carregador de fontes tolerante a arquivos ausentes.

Uso nos motores:
    try:
        from vollare import entrega, qa
    except ImportError:
        from vollare_compat import entrega, qa   # ou import direto deste módulo
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from PIL import ImageFont

# Fontes DejaVu presentes na maioria dos Linux; no Windows, Georgia/Arial.
_FONTES_FALLBACK = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    r"C:\Windows\Fonts\georgia.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]


def carregar_fonte(caminho: str | Path | None, tamanho: int):
    """Tenta `caminho`, depois as fontes DejaVu/sistema, depois load_default.

    Nunca levanta por fonte ausente — devolve sempre uma fonte usável.
    """
    candidatos: list[Path] = []
    if caminho:
        candidatos.append(Path(caminho))
    candidatos.extend(Path(p) for p in _FONTES_FALLBACK)
    for cand in candidatos:
        try:
            if cand.exists():
                return ImageFont.truetype(str(cand), tamanho)
        except Exception:
            continue
    try:
        return ImageFont.load_default(size=tamanho)
    except TypeError:
        return ImageFont.load_default()


def _executar_loudnorm_json(path: str) -> dict:
    """Roda loudnorm em modo medição e devolve o JSON impresso pelo ffmpeg."""
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    texto = (proc.stderr or "") + (proc.stdout or "")
    inicio = texto.rfind("{")
    fim = texto.rfind("}")
    if inicio != -1 and fim > inicio:
        try:
            return json.loads(texto[inicio:fim + 1])
        except json.JSONDecodeError:
            pass
    return {}


class _Entrega:
    @staticmethod
    def normalizar_audio_aac(entrada: str, saida: str, alvo_lufs: float = -14.0, tp_max: float = -1.9) -> str:
        """Normaliza áudio para alvo LUFS / true peak via ffmpeg loudnorm."""
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(entrada),
             "-af", f"loudnorm=I={alvo_lufs}:TP={tp_max}:LRA=11",
             "-c:a", "aac", "-b:a", "192k", str(saida)],
            check=True,
        )
        return saida


class _Qa:
    @staticmethod
    def medir_audio(path: str) -> dict:
        """Mede loudness com loudnorm; devolve dict (vazio se não for possível medir)."""
        med = _executar_loudnorm_json(path)
        if not med:
            return {"arquivo": str(path), "medido": False}
        return {"arquivo": str(path), "medido": True, **med}


entrega = _Entrega()
qa = _Qa()
