"""Fixtures compartilhadas: ffmpeg sintético, caminhos do repo."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
for _p in (
    REPO_ROOT,
    REPO_ROOT / "bin",
    REPO_ROOT / "motores",
    REPO_ROOT / "motores" / "2d_vox_colagem",
    REPO_ROOT / "motores" / "3d_cinematico_dialogo",
    REPO_ROOT / "motores" / "2d_tinta_e_pino",
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")


def pytest_configure():
    pass


@pytest.fixture(scope="session")
def ffmpeg_disponivel():
    if not FFMPEG or not FFPROBE:
        pytest.skip("ffmpeg/ffprobe não encontrados no PATH")
    return True


def criar_segmento(destino: Path, cor: str = "red", dur: float = 1.0, tamanho: str = "144x256") -> Path:
    """Gera um MP4 sintético curto (vídeo + tom de áudio) com ffmpeg real."""
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "lavfi", "-i", f"color=c={cor}:s={tamanho}:d={dur}:r=30",
            "-f", "lavfi", "-i", f"sine=frequency=440:duration={dur}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
            str(destino),
        ],
        check=True,
    )
    return destino


def criar_audio(destino: Path, dur: float = 1.0, freq: int = 440) -> Path:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
         "-i", f"sine=frequency={freq}:duration={dur}",
         "-c:a", "pcm_s16le", str(destino)],
        check=True,
    )
    return destino


@pytest.fixture
def pasta_segmentos(tmp_path, ffmpeg_disponivel):
    """Pasta com seg1/seg2/seg10 (criados fora de ordem) + voz/trilha."""
    pasta = tmp_path / "segments"
    pasta.mkdir()
    criar_segmento(pasta / "seg10.mp4", cor="blue")
    criar_segmento(pasta / "seg1.mp4", cor="red")
    criar_segmento(pasta / "seg2.mp4", cor="green")
    criar_audio(pasta / "voz.wav")
    criar_audio(pasta / "trilha.wav", freq=220)
    return pasta
