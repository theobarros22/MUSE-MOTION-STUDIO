"""Docs/skill: modos alinhados, referências existentes, sem bugs conhecidos."""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def test_modos_da_skill_existem_nas_referencias():
    skill = (REPO / "SKILL.md").read_text(encoding="utf-8")
    modos = re.findall(r"`(2D-[A-Z0-9]+|2\.5D-[A-Z0-9]+|3D-[A-Z0-9]+|REALISTA-[A-Z0-9]+)`", skill)
    assert set(modos) == {
        "2D-PAPEL", "2D-TINTA", "2D-VOX", "2D-CLASSICO", "2D-PIXEL",
        "2.5D-CHIAROSCURO", "2.5D-CARTOON3D",
        "3D-CINEMA", "3D-CLAY", "REALISTA-ACAO",
    }
    estilos_2d = (REPO / "references" / "estilos_2d_desenho_muse.md").read_text(encoding="utf-8")
    estilos_3d = (REPO / "references" / "estilos_3d_animacao_muse.md").read_text(encoding="utf-8")
    for modo in modos:
        assert modo in estilos_2d or modo in estilos_3d, f"modo {modo} sem STYLE LOCK nas referências"


def test_prompt_6_camadas_nao_cita_arquivo_inexistente():
    texto = (REPO / "references" / "prompt_6_camadas_muse.md").read_text(encoding="utf-8")
    assert "estilos_vollare_muse.md" not in texto
    assert "estilos_2d_desenho_muse.md" in texto
    assert "estilos_3d_animacao_muse.md" in texto


def test_nenhum_arquivo_python_tem_filter_complex_invalido():
    # Só o código de produção (bin/ e motores/) — os próprios testes
    # citam a string proibida ao verificá-la, e não contam aqui.
    alvos = [*(REPO / "bin").rglob("*.py"), *(REPO / "motores").rglob("*.py")]
    assert alvos, "nenhum .py encontrado em bin/ ou motores/"
    for py in alvos:
        assert '"-/filter_complex"' not in py.read_text(encoding="utf-8", errors="ignore"), str(py)


def test_skill_declara_padrao_de_audio():
    skill = (REPO / "SKILL.md").read_text(encoding="utf-8")
    assert "-14.0 LUFS" in skill and "-1.9 dBTP" in skill


def test_readme_documenta_testes():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert "pytest" in readme.lower()
    assert "tests" in readme.lower()
