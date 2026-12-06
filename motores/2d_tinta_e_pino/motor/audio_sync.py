"""Mixagem V3: voz + trilha limpa com ducking + SFX reais da biblioteca local (nunca sintético) + -14 LUFS."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List, Tuple

BIBLIOTECA_SFX_PADRAO = Path(r"A:\POLITICA\SOM\drive-download-20260608T014539Z-3-001\Anime SFX")

MAPA_SFX_REAIS = {
    "chicote": BIBLIOTECA_SFX_PADRAO / "Anime woosh.mp3",
    "choque": BIBLIOTECA_SFX_PADRAO / "Impact.wav",
    "impacto": BIBLIOTECA_SFX_PADRAO / "Kick impact.mp3",
    "risada": BIBLIOTECA_SFX_PADRAO / "Giggle.wav",
    "roupa": BIBLIOTECA_SFX_PADRAO / "Clothes ruffling 1.mp3",
    "suspiro": BIBLIOTECA_SFX_PADRAO / "Breath.mp3",
    "quebra": BIBLIOTECA_SFX_PADRAO / "Rock break.mp3",
    "dash": BIBLIOTECA_SFX_PADRAO / "DB Dash.wav",
}


def mixar_eventos_sfx(
    duracao_s: float,
    eventos: List[Tuple[float, str, float]],
    saida_wav: Path,
    voz_path: Path | None = None,
    trilha_path: Path | None = None,
    trilha_db: float = -22.0,
) -> Path:
    """
    Mixa voz + trilha limpa (com fade-out suave e volume contido) + SFX reais da biblioteca.
    Normaliza a saída para -14 LUFS (-1.9 dBTP, padrão da SKILL.md).
    """
    validos: List[Tuple[float, Path, float]] = []
    for t_s, tipo, ganho_db in eventos:
        arq = Path(tipo) if Path(tipo).exists() else MAPA_SFX_REAIS.get(tipo)
        if arq and arq.exists():
            validos.append((max(0.0, t_s), arq, ganho_db))

    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={duracao_s:.3f}"]
    filtros = []
    mix_labels = ["[0:a]"]
    idx = 1

    if voz_path and voz_path.exists():
        cmd += ["-i", str(voz_path)]
        filtros.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.5dB[v0]")
        mix_labels.append("[v0]")
        idx += 1

    if trilha_path and trilha_path.exists():
        cmd += ["-stream_loop", "-1", "-i", str(trilha_path)]
        fade_ini = max(0.0, duracao_s - 2.5)
        filtros.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"atrim=0:{duracao_s:.3f},afade=t=in:st=0:d=1.2,afade=t=out:st={fade_ini:.2f}:d=2.5,"
            f"volume={trilha_db}dB[trilha]"
        )
        mix_labels.append("[trilha]")
        idx += 1

    for t_s, arq, ganho_db in validos:
        cmd += ["-i", str(arq)]
        ms = int(round(t_s * 1000))
        filtros.append(
            f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"atrim=0:1.1,afade=t=out:st=0.75:d=0.35,"
            f"volume={ganho_db}dB,adelay={ms}|{ms}[s{idx}]"
        )
        mix_labels.append(f"[s{idx}]")
        idx += 1

    n_in = len(mix_labels)
    filtros.append(
        f"{''.join(mix_labels)}amix=inputs={n_in}:duration=first:normalize=0,"
        f"loudnorm=I=-14:TP=-1.9:LRA=11[aout]"
    )
    cmd += [
        "-filter_complex",
        ";".join(filtros),
        "-map",
        "[aout]",
        "-t",
        f"{duracao_s:.3f}",
        "-ar",
        "48000",
        "-ac",
        "2",
        str(saida_wav),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return saida_wav
