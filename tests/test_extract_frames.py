"""extract_frames: integração com ffmpeg real + erros claros."""
import subprocess

import pytest
from PIL import Image

import extract_frames as ef
from conftest import criar_segmento


def test_duracao_mp4_sintetico(tmp_path, ffmpeg_disponivel):
    mp4 = criar_segmento(tmp_path / "seg1.mp4", dur=1.0)
    assert ef.duracao(mp4) == pytest.approx(1.0, abs=0.15)


def test_duracao_arquivo_corrompido_da_erro_claro(tmp_path):
    ruim = tmp_path / "ruim.mp4"
    ruim.write_bytes(b"nao e um mp4")
    with pytest.raises(RuntimeError, match="ffprobe"):
        ef.duracao(ruim)


def test_por_clipe_zero_retorna_2(tmp_path):
    assert ef.main([str(tmp_path), "--por-clipe", "0"]) == 2


def test_alvo_inexistente_retorna_2(tmp_path):
    assert ef.main([str(tmp_path / "nao-existe"), "--por-clipe", "3"]) == 2


def test_pasta_vazia_retorna_1(tmp_path):
    assert ef.main([str(tmp_path)]) == 1


def test_folha_contato_3_clipes(tmp_path, pasta_segmentos):
    saida = tmp_path / "qa.jpg"
    assert ef.main([str(pasta_segmentos), "--por-clipe", "2", "--saida", str(saida)]) == 0
    assert saida.exists() and saida.stat().st_size > 0
    with Image.open(saida) as im:
        # 3 clipes x 2 frames = 6 imagens, 5 colunas x 2 linhas;
        # frames 144x256 -> thumb 270x480
        assert im.size == (270 * 5, 480 * 2)
    qa_dir = pasta_segmentos / "_qa_frames"
    assert len(list(qa_dir.glob("*.jpg"))) == 6


def test_folha_contato_arquivo_unico(tmp_path, ffmpeg_disponivel):
    mp4 = criar_segmento(tmp_path / "unico.mp4", dur=1.0)
    saida = tmp_path / "qa_unico.jpg"
    assert ef.main([str(mp4), "--por-clipe", "1", "--saida", str(saida)]) == 0
    assert saida.exists()
