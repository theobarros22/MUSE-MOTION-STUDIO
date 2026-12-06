"""Motor Tinta: validação de projeto + render --prova/--render (integração)."""
import subprocess
import sys
import types
from pathlib import Path

import pytest
from PIL import Image

from motor.render import carregar_modulo_projeto, validar_projeto

PRODUCAO_MINIMA = '''
from PIL import Image
FPS = 10
TAMANHO_SAIDA = (72, 128)
TOMADAS = [{"duracao": 0.3, "enquadramento": "medio", "legendas": []}]
EVENTOS_SFX = []
VOZ_PATH = None
TRILHA_PATH = None
TRILHA_DB = -22.0
NOME_SAIDA = "video_final.mp4"

def renderizar_quadro_tomada(tomada, t_local, frame_global, fps):
    return Image.new("RGB", TAMANHO_SAIDA, (244, 236, 216))

def gerar_folha_design(saida):
    Image.new("RGB", (72, 128), (244, 236, 216)).save(saida)
'''


def _escrever_projeto(tmp_path, codigo=PRODUCAO_MINIMA):
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "producao.py").write_text(codigo, encoding="utf-8")
    return proj


def test_validar_projeto_ok(tmp_path):
    mod = carregar_modulo_projeto(_escrever_projeto(tmp_path))
    validar_projeto(mod, tmp_path)  # não levanta


def test_validar_projeto_sem_tomadas():
    mod = types.SimpleNamespace(FPS=30, TAMANHO_SAIDA=(720, 1280), TOMADAS=[])
    with pytest.raises(ValueError, match="TOMADAS"):
        validar_projeto(mod, Path("."))


def test_validar_projeto_tomada_sem_duracao():
    mod = types.SimpleNamespace(
        FPS=30, TAMANHO_SAIDA=(720, 1280),
        TOMADAS=[{"enquadramento": "medio"}],
    )
    with pytest.raises(ValueError, match="duracao"):
        validar_projeto(mod, Path("."))


def test_validar_projeto_duracao_zero():
    mod = types.SimpleNamespace(
        FPS=30, TAMANHO_SAIDA=(720, 1280),
        TOMADAS=[{"duracao": 0, "enquadramento": "medio"}],
    )
    with pytest.raises(ValueError, match="duracao"):
        validar_projeto(mod, Path("."))


def test_carregar_projeto_inexistente():
    with pytest.raises(FileNotFoundError, match="producao.py"):
        carregar_modulo_projeto(Path("/tmp/nao-existe-proj-tinta"))


def test_audio_sync_usa_tp_menos_1_9():
    from motor import audio_sync
    src = Path(audio_sync.__file__).read_text(encoding="utf-8")
    assert "TP=-1.9" in src
    assert "TP=-1.5" not in src


def test_render_prova_gera_folha_e_frame0(tmp_path):
    proj = _escrever_projeto(tmp_path)
    render_py = Path(__file__).resolve().parents[1] / "motores" / "2d_tinta_e_pino" / "motor" / "render.py"
    r = subprocess.run(
        [sys.executable, str(render_py), str(proj), "--prova"],
        capture_output=True, text=True, timeout=120,
    )
    assert r.returncode == 0, r.stderr + r.stdout
    assert (proj / "saida" / "folha_contato.png").exists()
    assert (proj / "saida" / "frame_0_capa.png").exists()


def test_render_completo_concat_com_cwd(tmp_path):
    """Regressão P0: o concat com lista.txt relativa só funciona com cwd=pasta_tom."""
    proj = _escrever_projeto(tmp_path)
    render_py = Path(__file__).resolve().parents[1] / "motores" / "2d_tinta_e_pino" / "motor" / "render.py"
    r = subprocess.run(
        [sys.executable, str(render_py), str(proj), "--render", "--workers", "1"],
        capture_output=True, text=True, timeout=180,
    )
    assert r.returncode == 0, r.stderr + r.stdout
    final = proj / "saida" / "video_final.mp4"
    assert final.exists() and final.stat().st_size > 0
    assert (proj / "saida" / "tomadas" / "t01.mp4").exists()
