"""Testes de bin/qa_video.py e bin/batch_factory.py (incorporações claude-animated-shorts, MoneyPrinterTurbo e PixelCore)."""
import json
import subprocess
from pathlib import Path

import pytest

import batch_factory as bf
import qa_video as qv
import stitch_and_master as sm
from validacao import validar_prompt_6_camadas


def test_batch_factory_template_e_processamento(tmp_path):
    manifesto = bf.TEMPLATE_MANIFESTO
    resumo = bf.processar_manifesto(manifesto, tmp_path)
    assert resumo["total_videos"] == 1
    pasta_v = tmp_path / "v01_dois_patinhos_30s"
    p1 = pasta_v / "prompt_seg1.txt"
    p2 = pasta_v / "prompt_seg2.txt"
    plano = pasta_v / "pipeline_plan.json"
    assert p1.is_file() and p2.is_file() and plano.is_file()
    assert validar_prompt_6_camadas(p1.read_text(encoding="utf-8")) == []
    txt2 = p2.read_text(encoding="utf-8")
    assert validar_prompt_6_camadas(txt2) == []
    assert "Continuation segment 2 of 2" in txt2
    assert "resume_from_snapshot_id" in txt2
    dados_plano = json.loads(plano.read_text(encoding="utf-8"))
    assert list(dados_plano["stages"].keys()) == list(bf.PIPELINE_STAGES)


def test_batch_factory_pixel_ativa_pixel_crisp(tmp_path):
    manifesto = {
        "lote": "pixel_test",
        "videos": [{
            "id": "v_pixel_01",
            "modo": "2D-PIXEL",
            "personagem": "16-bit lantern keeper",
            "segmentos": [{"tema": "Clocktower dusk loop"}],
        }],
    }
    resumo = bf.processar_manifesto(manifesto, tmp_path)
    cmd = resumo["videos"][0]["comandos_pos"]["stitch_master"]
    assert "--pixel-crisp" in cmd


def test_batch_factory_rejeita_referencia_nao_ascii(tmp_path):
    manifesto = {
        "lote": "bad_ref",
        "videos": [{
            "id": "v_bad",
            "modo": "2.5D-CARTOON3D",
            "referencia": "cena_ação.jpg",
            "segmentos": [{"tema": "Teste"}],
        }],
    }
    with pytest.raises(ValueError, match="não-ASCII"):
        bf.processar_manifesto(manifesto, tmp_path)


def test_qa_video_audita_mp4_sintetico(tmp_path, pasta_segmentos):
    saida = tmp_path / "master_qa.mp4"
    assert sm.main(["--pasta", str(pasta_segmentos), "--saida", str(saida), "--pixel-crisp"]) == 0
    rel = qv.auditar_video(saida, ignorar_freeze=True)
    assert rel["decode_ok"] is True
    assert rel["meta"]["width"] == 720 and rel["meta"]["height"] == 1280
    assert rel["audio"] is not None
    assert rel["veredito"] in ("APROVADO", "AJUSTE LEVE")

    json_out = tmp_path / "qa.json"
    assert qv.main([str(saida), "--ignorar-freeze", "--json-out", str(json_out)]) == 0
    assert json_out.is_file()


def test_qa_video_detecta_preto(tmp_path):
    preto = tmp_path / "preto.mp4"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y",
        "-f", "lavfi", "-i", "color=c=black:s=360x640:d=1.0:r=24",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=1.0",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(preto),
    ], check=True)
    rel = qv.auditar_video(preto)
    assert len(rel["black_frames"]) >= 1
    assert rel["veredito"] == "AJUSTE LEVE"


def test_stitch_com_legenda_srt(tmp_path, pasta_segmentos):
    srt = tmp_path / "teste.srt"
    srt.write_text("1\n00:00:00,000 --> 00:00:00,500\nTeste legenda\n", encoding="utf-8")
    saida = tmp_path / "com_legenda.mp4"
    assert sm.main(["--pasta", str(pasta_segmentos), "--saida", str(saida), "--legenda", str(srt)]) == 0
    assert saida.is_file() and saida.stat().st_size > 1000
