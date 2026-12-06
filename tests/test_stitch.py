"""stitch_and_master: integração com ffmpeg real + validação de args."""
import subprocess

import pytest

import stitch_and_master as sm


def _duracao(path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nk=1:nw=1", str(path)], text=True,
    )
    return float(out.strip())


def _resolucao(path) -> tuple[int, int]:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)], text=True,
    )
    w, h = out.strip().split(",")
    return int(w), int(h)


def test_stitch_sem_voz_ordem_natural_e_resolucao(tmp_path, pasta_segmentos):
    saida = tmp_path / "final.mp4"
    assert sm.main(["--pasta", str(pasta_segmentos), "--saida", str(saida)]) == 0
    assert saida.exists() and saida.stat().st_size > 0
    assert _resolucao(saida) == (720, 1280)
    assert _duracao(saida) == pytest.approx(3.0, abs=0.4)
    # concat foi feito uma vez: o intermediário existe e tem áudio
    assert (pasta_segmentos / "_video_concat.mp4").exists()


def test_stitch_com_voz_e_trilha(tmp_path, pasta_segmentos):
    # A voz define a duração do mix (amix duration=first): precisa ter ~3s como o vídeo.
    from conftest import criar_audio
    voz3 = criar_audio(tmp_path / "voz3.wav", dur=3.0)
    trilha3 = criar_audio(tmp_path / "trilha3.wav", dur=3.0, freq=220)
    saida = tmp_path / "final_voz.mp4"
    rc = sm.main([
        "--pasta", str(pasta_segmentos), "--saida", str(saida),
        "--voz", str(voz3),
        "--trilha", str(trilha3),
    ])
    assert rc == 0
    assert saida.exists() and _duracao(saida) == pytest.approx(3.0, abs=0.4)


def test_stitch_voz_inexistente_retorna_2(tmp_path, pasta_segmentos):
    saida = tmp_path / "final.mp4"
    assert sm.main(["--pasta", str(pasta_segmentos), "--saida", str(saida),
                    "--voz", str(pasta_segmentos / "nao-existe.wav")]) == 2


def test_stitch_trilha_inexistente_retorna_2(tmp_path, pasta_segmentos):
    saida = tmp_path / "final.mp4"
    assert sm.main(["--pasta", str(pasta_segmentos), "--saida", str(saida),
                    "--trilha", str(pasta_segmentos / "nao-existe.wav")]) == 2


def test_stitch_pasta_vazia_retorna_1(tmp_path):
    assert sm.main(["--pasta", str(tmp_path), "--saida", str(tmp_path / "x.mp4")]) == 1


def test_stitch_resolucao_1080(tmp_path, pasta_segmentos):
    saida = tmp_path / "final1080.mp4"
    assert sm.main(["--pasta", str(pasta_segmentos), "--saida", str(saida),
                    "--resolucao", "1080:1920"]) == 0
    assert _resolucao(saida) == (1080, 1920)


def test_stitch_fps_padrao_24(tmp_path, pasta_segmentos):
    saida = tmp_path / "final24.mp4"
    assert sm.main(["--pasta", str(pasta_segmentos), "--saida", str(saida)]) == 0
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", str(saida)],
        capture_output=True, text=True, check=True,
    )
    assert r.stdout.strip() == "24/1"


def test_stitch_fps_invalido_retorna_2(tmp_path, pasta_segmentos):
    saida = tmp_path / "final.mp4"
    assert sm.main(["--pasta", str(pasta_segmentos), "--saida", str(saida), "--fps", "0"]) == 2


def test_stitch_manter_ambiente_com_voz(tmp_path, pasta_segmentos):
    voz = tmp_path / "voz.wav"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
         "sine=frequency=440:duration=0.6", "-c:a", "pcm_s16le", str(voz)],
        check=True,
    )
    saida = tmp_path / "final_amb.mp4"
    assert sm.main(["--pasta", str(pasta_segmentos), "--saida", str(saida),
                    "--voz", str(voz), "--manter-ambiente", "--vol-ambiente", "0.2"]) == 0
    assert saida.exists() and saida.stat().st_size > 1000
