"""Motor Vox: funções puras + regressões dos bugs P0."""
import json
from pathlib import Path

import pytest
from PIL import Image, ImageDraw, ImageFont

import montar_vox_biblico_9x16 as vox


def test_repo_root_aponta_para_raiz_do_repo():
    assert (vox.REPO_ROOT / "SKILL.md").exists()
    assert vox.REPO_ROOT.name.lower() == "muse-motion-studio"


def test_import_nao_exige_vollare():
    # Se o import no topo tivesse falhado, este módulo nem carregaria.
    assert hasattr(vox, "entrega") and hasattr(vox, "qa")
    assert hasattr(vox.entrega, "normalizar_audio_aac")
    assert hasattr(vox.qa, "medir_audio")


def test_split_frases_basico():
    out = vox._split_legenda_frases("Deus falou. O povo ouviu!", 0.0, 4.0, None)
    assert [t for _, _, t in out] == ["Deus falou.", "O povo ouviu!"]
    assert out[0][0] == pytest.approx(0.0)
    assert out[-1][1] == pytest.approx(4.0)
    # Tempos crescentes e sem sobreposição
    for (s0, e0, _), (s1, e1, _) in zip(out, out[1:]):
        assert e0 <= s1 + 1e-6 and s0 < e0


def test_split_frases_vazio():
    assert vox._split_legenda_frases("", 1.0, 3.0, None) == [(1.0, 3.0, "")]
    assert vox._split_legenda_frases("   ", 1.0, 3.0, None) == [(1.0, 3.0, "")]


def test_split_frases_com_alinhamento_json(tmp_path):
    alinh = tmp_path / "b1.json"
    palavras = [{"t0": 0.0, "t1": 0.5}, {"t0": 0.5, "t1": 1.0},
                {"t0": 1.0, "t1": 1.5}, {"t0": 1.5, "t1": 2.0}]
    alinh.write_text(json.dumps({"palavras": palavras}), encoding="utf-8")
    out = vox._split_legenda_frases("Deus falou. O povo ouviu!", 10.0, 12.0, alinh)
    assert len(out) == 2
    assert out[0][0] == pytest.approx(10.0)
    assert out[-1][1] == pytest.approx(12.0)


def test_split_frase_longa_quebra_na_virgula():
    texto = "Em uma noite silenciosa, quando ninguém esperava nada, o anjo apareceu de repente."
    out = vox._split_legenda_frases(texto, 0.0, 6.0, None)
    assert len(out) == 2
    assert out[0][2].endswith(",")
    assert "".join(t for _, _, t in out).replace(" ", "") == texto.replace(" ", "")


def test_wrap_words_respeita_largura_maxima():
    fonte = ImageFont.load_default()
    draw = ImageDraw.Draw(Image.new("RGB", (800, 200)))
    linhas = vox._wrap_words(draw, "um dois tres quatro cinco seis", fonte, 60)
    assert len(linhas) >= 2
    assert " ".join(linhas) == "um dois tres quatro cinco seis"
    # Uma palavra sozinha, maior que o máximo, ainda aparece (não some)
    assert vox._wrap_words(draw, "supercalifragilistica", fonte, 10) == ["supercalifragilistica"]


def test_fonte_tolerante_a_arquivo_ausente():
    fonte = vox.carregar_fonte("/caminho/que/nao/existe.ttf", 30)
    assert fonte is not None
    draw = ImageDraw.Draw(Image.new("RGB", (100, 100)))
    assert draw.textlength("teste", font=fonte) > 0


def test_sem_filter_complex_invalido_no_fonte():
    src = Path(vox.__file__).read_text(encoding="utf-8")
    assert '"-/filter_complex"' not in src
    assert "-filter_complex_script" in src


def test_sfx_ausente_e_pulado_no_mix(tmp_path, monkeypatch):
    """montar_audio_mix com SFX inexistentes não deve tentar -i em arquivo ausente."""
    # Cria vozes de 0.5s com ffmpeg se disponível, senão pula.
    import shutil
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg ausente")
    import subprocess
    voz = tmp_path / "voz.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    "sine=frequency=440:duration=0.5", "-c:a", "libmp3lame", str(voz)], check=True)
    trilha = tmp_path / "trilha.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    "sine=frequency=220:duration=0.5", "-c:a", "pcm_s16le", str(trilha)], check=True)
    cenas = [{"id": "c01", "t0": 0.0, "t1": 0.5, "audio": str(voz),
              "sfx": "stamp", "falas": [(0.0, 0.25, "Olá."), (0.25, 0.5, "Mundo.")]}]
    chamadas = []
    real_run = subprocess.run

    def fake_run(cmd, *a, **k):
        chamadas.append(cmd)
        return real_run(cmd, *a, **k)

    monkeypatch.setattr(subprocess, "run", fake_run)
    # Aponta SFX para arquivos inexistentes
    monkeypatch.setattr(vox, "SFX_MAP", {k: Path("/nao/existe.wav") for k in vox.SFX_MAP})
    out = vox.montar_audio_mix(cenas, 0.5, tmp_path, trilha)
    assert out.exists()
    # Nenhum comando ffmpeg deve referenciar /nao/existe.wav
    assert not any("/nao/existe.wav" in str(c) for c in chamadas)
